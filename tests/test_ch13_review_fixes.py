"""Regression tests for chapter 13 of the statistics book (agreement, reliability and diagnostic accuracy).

A1  The predictive values "where N % have it" (sdata.compare_to_truth(sensitivity=, specificity=, prevalence=) and
    prevalence= on compare_to_truth) were printed as shares of the counts of 1000 rounded to whole people, not by
    Bayes' rule, so the words disagreed with the table given back: 15.3 % for a true 15.4 % (sensitivity 90,
    specificity 95, prevalence 1 %), 9.09 % for 8.26 % (90, 99, 0.1 %). At 0.04 % it said "0 have it: the test finds
    0" and "0 (0 %) really have it" for a true 3.48 %. The percents now come from Bayes' rule, and a rare condition is
    counted out of 10,000 people or more, so at least one person has it.
A2  Krippendorff's alpha dropped every row with an empty cell before calling R icr::krippalpha(), which uses every
    value that can be paired. Krippendorff's own example with gaps (4 coders, 12 units) gave 0.653 instead of the
    published 0.743. Rows with an empty cell are now kept for test_method="krippendorff" only.
"""

import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


def test_predictive_values_at_a_prevalence_follow_bayes_not_rounded_counts(capsys):
    got = sdata.compare_to_truth(sensitivity=90, specificity=95, prevalence=1)
    said = _said(capsys)
    assert "(15.4 %)" in said  # 0.9 * 0.01 / (0.9 * 0.01 + 0.05 * 0.99) = 0.15385
    assert got.get_cell_at(row=0, column="estimate") == pytest.approx(0.009 / 0.0585, rel=1e-12)
    sdata.compare_to_truth(sensitivity=90, specificity=99, prevalence=0.1)
    assert "(8.26 %)" in _said(capsys)  # 0.0009 / 0.01089 = 0.082645
    sdata.compare_to_truth(sensitivity=90, specificity=99, prevalence=0.04)
    said = _said(capsys)
    assert "(3.48 %)" in said  # 0.00036 / 0.010356 = 0.034762
    assert "0 have it" not in said and "(0 %)" not in said


def test_prevalence_option_on_a_table_follows_bayes(capsys):
    table = sdata.get_example("clinic")
    got = table.compare_to_truth("rapid_test", truth="infected", prevalence=1)
    said = _said(capsys)
    ppv = got.keep_rows_where("measure", is_equal_to="positive predictive value where 1 % have it")
    value = ppv.get_cell_at(row=0, column="estimate")
    assert value == pytest.approx(0.78 * 0.01 / (0.78 * 0.01 + (1 - 140 / 150) * 0.99), rel=1e-9)
    assert f"({value * 100:.3g} %)" in said  # 10.6 %, not the 10.8 % of 8 of 74 rounded people


def test_krippendorff_alpha_uses_rows_with_an_empty_cell(needs_r, capsys):
    # Krippendorff (2011), Computing Krippendorff's alpha-reliability: 4 coders, 12 units, nominal, with gaps;
    # published alpha 0.743, as R icr::krippalpha on every value (0.653 on the 8 complete units only)
    letters = dict(zip(range(1, 6), "abcde"))
    raw = {"c1": [1, 2, 3, 3, 2, 1, 4, 1, 2, None, None, None],
           "c2": [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, None, 3],
           "c3": [None, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, None],
           "c4": [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, None]}
    table = sdata.table({k: [None if v is None else letters[v] for v in vs] for k, vs in raw.items()})
    result = table.find_agreement_between("c1", "c2", "c3", "c4", test_method="krippendorff")
    assert round(result.get_cell_at(row=0, column="estimate"), 3) == 0.743
    said = _said(capsys)
    assert "12 rows (4 of them with an empty cell" in said
    # numbers (interval data): the published 0.849
    numbers = sdata.table({k: [None if v is None else float(v) for v in vs] for k, vs in raw.items()})
    result = numbers.find_agreement_between("c1", "c2", "c3", "c4", test_method="krippendorff")
    assert round(result.get_cell_at(row=0, column="estimate"), 3) == 0.849


def test_other_agreement_measures_still_leave_out_rows_with_an_empty_cell(capsys):
    table = sdata.table({"a": ["x", "y", "x", None, "y", "x"], "b": ["x", "y", "y", "x", "y", "x"]})
    result = table.find_agreement_between("a", "b")
    assert result.get_cell_at(row=0, column="rows") == 5
