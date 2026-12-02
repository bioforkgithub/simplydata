"""Reflex sweep fixes, part a (table summaries, tests, correlations, models): each fix that needs no new name.

Each test failed on origin/main 8391c39 and passes after its fix. The rank in each comment is the rank in the reflex
sweep's findings."""
import pytest

import simplydata as sdata
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _marks(fast=False):
    with sdata.hide_answer_lines():
        table = sdata.get_example("marks")
        return sdata.table(table.as_pandas(), fast=fast)


# ---------------------------------------------------------------- rank 8: test_method= capitals do not matter
@pytest.mark.parametrize("fast", ENGINES)
def test_test_method_capitals_do_not_matter_in_correlation(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.find_correlation_between("marks", "hours", test_method="Pearson")
        want = table.find_correlation_between("marks", "hours", test_method="pearson")
    assert got == want


@pytest.mark.parametrize("fast", ENGINES)
def test_test_method_capitals_do_not_matter_in_compare_averages(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.compare_averages_of("marks", for_each_group_in="subject", test_method="ANOVA").as_pandas()
        want = table.compare_averages_of("marks", for_each_group_in="subject", test_method="anova").as_pandas()
    assert got.equals(want)


# ---------------------------------------------------------------- ranks 10, 32, 64: pointers by analogy
@pytest.mark.parametrize("guess, said", [
    ("find_minimum_of", 'table.find_smallest_of("marks"'),
    ("find_maximum_of", 'table.find_biggest_of("marks"'),
    ("find_first_of", 'show=["first"]'),
    ("find_last_of", 'show=["last"]'),
    ("find_skewness_of", 'show=["skewness"]'),
    ("find_kurtosis_of", 'show=["kurtosis"]'),
    ("find_standard_error_of", 'show=["standard error"]'),
    ("find_quartiles_of", 'show=["percentile 25", "median", "percentile 75"]'),
    ("find_interquartile_range_of", 'show=["interquartile range"]'),
    ("find_coefficient_of_variation_of", 'show=["coefficient of variation"]'),
])
def test_find_words_guessed_by_analogy_point_to_the_word(guess, said):
    with pytest.raises(MissingWordError) as info:
        getattr(sdata.get_example("marks"), guess)
    assert "In simplydata this is table." in str(info.value) and said in str(info.value), str(info.value)


def test_the_find_pointers_run():
    table = _marks()
    with sdata.hide_answer_lines():
        first = table.find_summary_of("marks", show=["first"], for_each_group_in="class")
        assert first.get_column_names() == ["column", "class", "first"]
        table.find_summary_of("marks", show=["percentile 25", "median", "percentile 75", "skewness", "kurtosis",
                                             "standard error", "interquartile range", "coefficient of variation"])
        assert len(table.keep_first_rows(1, for_each_group_in="class")) == 3
