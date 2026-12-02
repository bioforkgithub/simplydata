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


# ---------------------------------------------------------------- rank 12: two group columns point to explain()
def test_compare_averages_of_two_group_columns_points_to_explain():
    table = _marks()
    with pytest.raises(sdata.SimplydataError) as info:
        table.compare_averages_of("marks", for_each_group_in=["class", "subject"])
    said = str(info.value)
    pointed = 'table.explain("marks", using=["class", "subject"], table_of_tests="type 2")'
    assert pointed in said, said
    with sdata.hide_answer_lines():
        result = table.explain("marks", using=["class", "subject"], table_of_tests="type 2")
    assert len(result) > 0


# ---------------------------------------------------------------- ranks 25, 67: the default said out loud
SD_NOTE = "Divided by n - 1 (the sample standard deviation"
LINEAR_NOTE = "the linear rule of NumPy, pandas and R quantile(type = 7)"


@pytest.mark.parametrize("fast", ENGINES)
def test_standard_deviation_says_it_divides_by_n_minus_1(fast, capsys):
    table = _marks(fast)
    capsys.readouterr()
    got = table.find_standard_deviation_of("marks")
    assert got == pytest.approx(table.as_pandas()["marks"].std(ddof=1))
    assert SD_NOTE in capsys.readouterr().out
    table.find_standard_deviation_of("marks", for_each_group_in="class")
    assert SD_NOTE in capsys.readouterr().out
    table.get_column("marks").find_standard_deviation()
    assert SD_NOTE in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_percentile_says_how_in_between_values_are_worked_out(fast, capsys):
    table = _marks(fast)
    capsys.readouterr()
    got = table.find_percentile_of("marks", 90)
    assert got == pytest.approx(table.as_pandas()["marks"].quantile(0.9))
    assert LINEAR_NOTE in capsys.readouterr().out
    table.get_column("marks").find_percentile(90)
    assert LINEAR_NOTE in capsys.readouterr().out
