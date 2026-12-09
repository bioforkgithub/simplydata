"""Fix batch "silent wrong answers" (2026-11-30): every case found in the walk-throughs of the NumPy, SciPy, pandas,
statsmodels and SymPy guides where simplydata gave a wrong or misleading answer without a word. Each now gives the
right answer, or stops and shows the possible readings (behaviour rule 3). Each case has a test that fails on 272d8ee
(the commit the batch starts from); the tests whose names say "still" (and the ones without a note or with a seed)
guard what must stay as it was."""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError


# ---------------------------------------------------------------- comparison symbols give yes or no values (NumPy)
def test_equals_on_numbers_gives_one_yes_or_no_for_each_number():
    numbers = sdata.number_list([20, 30, 40, 50])
    same = numbers == 30
    assert same.as_numpy().tolist() == [False, True, False, False]
    assert (numbers != 30).as_numpy().tolist() == [True, False, True, True]


@pytest.mark.parametrize("compare, expected", [
    (lambda n: n < 35, [True, True, False, False]),
    (lambda n: n > 35, [False, False, True, True]),
    (lambda n: n <= 30, [True, True, False, False]),
    (lambda n: n >= 30, [False, True, True, True]),
    (lambda n: 35 > n, [True, True, False, False]),
])
def test_order_symbols_give_yes_or_no_values_as_turn_into_yes_or_no(compare, expected):
    numbers = sdata.number_list([20, 30, 40, 50])
    assert compare(numbers).as_numpy().tolist() == expected


def test_comparison_symbols_agree_with_turn_into_yes_or_no_on_empty_numbers(capsys):
    numbers = sdata.number_list([1, None, 3])
    word = numbers.turn_into_yes_or_no(is_not_equal_to=1).as_numpy().tolist()
    assert (numbers != 1).as_numpy().tolist() == word == [False, False, True]
    assert (numbers > 0).as_numpy().tolist() == numbers.turn_into_yes_or_no(is_above=0).as_numpy().tolist()


def test_grid_equals_grid_number_by_number():
    grid = sdata.number_grid([[1, 2], [3, 4]])
    other = sdata.number_grid([[1, 0], [3, 4]])
    assert (grid == other).as_numpy().tolist() == [[True, False], [True, True]]
    assert (grid < 3).as_numpy().tolist() == [[True, True], [False, False]]


def test_block_comparison_lines_up_like_the_sums():
    block = sdata.number_block(np.arange(8).reshape(2, 2, 2))
    assert (block > 3).as_numpy().tolist() == (np.arange(8).reshape(2, 2, 2) > 3).tolist()


def test_if_numbers_equal_other_stops_instead_of_quietly_false():
    numbers = sdata.number_list([20, 30, 40, 50])
    with pytest.raises(SimplydataError, match=r"check_if_same_as\(other\)"):
        "same" if numbers == sdata.number_list([20, 30, 40, 50]) else "different"


def test_numbers_are_still_not_equal_to_text_or_none_and_stay_hashable():
    numbers = sdata.number_list([1, 2])
    assert (numbers == None) is False  # noqa: E711 - the comparison itself is what is tested
    assert numbers not in [None, "a"]
    assert numbers in {numbers}


def test_comparing_numbers_that_do_not_line_up_says_so():
    with pytest.raises(SimplydataError, match="does not line up"):
        sdata.number_list([1, 2, 3]) == sdata.number_list([1, 2])


def test_table_equals_table_points_to_check_if_same_as():
    table = sdata.get_example("school")
    # table == other_table stopped here until 2026-12-01; the Python merge decision (Manish) makes it the one True or
    # False check_if_same_as gives (tests/test_python_merge.py), so this line asserted the old decision
    assert (table == sdata.get_example("school")) is True and table.check_if_same_as(sdata.get_example("school"))
    with pytest.raises(SimplydataError, match=r"keep_rows_where\(\"hours\", is_equal_to=3\)"):
        table == 3
    assert (table == None) is False  # noqa: E711


# ---------------------------------------------------------------- numbers[yes_no] as NumPy
def test_numbers_picked_by_yes_or_no_values_as_numpy(capsys):
    numbers = sdata.number_list([20, 30, 40, 50])
    kept = numbers[numbers > 25]
    assert kept.as_numpy().tolist() == [30, 40, 50]
    assert numbers.as_numpy().tolist() == [20, 30, 40, 50]  # NumPy's numbers[mask] is a new array
    assert "numbers itself is unchanged" in capsys.readouterr().out


def test_grid_picked_by_yes_or_no_values_gives_a_flat_list_as_numpy(capsys):
    grid = sdata.number_grid([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]])
    assert grid[grid < 5].as_numpy().tolist() == [1, 2, 3, 4]
    assert grid[(grid > 2) & (grid < 11)].as_numpy().tolist() == [3, 4, 5, 6, 7, 8, 9, 10]


def test_positions_in_square_brackets_count_from_0_as_in_python():
    # numbers[0] stopped here until 2026-12-01; positions now count from 0 (owner's decision), so [ ] indexes like a
    # Python list, and a position past the end still stops with words
    numbers = sdata.number_list([1, 2, 3])
    assert numbers[0] == list(numbers)[0] == 1 and numbers[-1] == list(numbers)[-1] == 3
    with pytest.raises(SimplydataError, match="positions count from 0"):
        numbers[3]


# ---------------------------------------------------------------- max(grid), sum(grid)
def test_max_of_a_grid_stops_instead_of_giving_a_row():
    grid = sdata.number_grid([[1, 2], [3, 4]])
    with pytest.raises(SimplydataError, match=r"grid.find_biggest\(\)"):
        max(grid)
    with pytest.raises(SimplydataError, match=r"grid.find_smallest\(\)"):
        min(grid)


def test_sum_of_a_grid_stops_instead_of_a_raw_error():
    with pytest.raises(SimplydataError, match=r"grid.find_total\(\)"):
        sum(sdata.number_grid([[1, 2], [3, 4]]))


def test_a_loop_over_a_grid_still_gives_its_rows_as_lists():
    assert list(sdata.number_grid([[1, 2], [3, 4]])) == [[1, 2], [3, 4]]


# ---------------------------------------------------------------- whole numbers past int64 do not wrap round
@pytest.mark.parametrize("make", [
    lambda: sdata.number_list([np.iinfo(np.int64).max]) + 1,
    lambda: sdata.number_list([np.iinfo(np.int64).max]).add(1),
    lambda: 1 + sdata.number_list([np.iinfo(np.int64).max]),
    lambda: sdata.number_list([np.iinfo(np.int64).min]) - 1,
    lambda: sdata.number_list([2 ** 62]) * 4,
])
def test_whole_numbers_past_the_limit_become_decimals_with_a_note(make, capsys):
    result = make().as_numpy()
    assert result.dtype.kind == "f"
    assert abs(result[0]) > 9e18
    assert "too big for whole numbers" in capsys.readouterr().out


def test_whole_numbers_within_the_limit_stay_whole_and_quiet(capsys):
    result = (sdata.number_list([2 ** 62, -3]) * 1 + 0 - 0).as_numpy()
    assert result.dtype.kind == "i" and result.tolist() == [2 ** 62, -3]
    assert capsys.readouterr().out == ""


# ---------------------------------------------------------------- a file of numbers without a line of names
def test_a_first_line_of_numbers_read_as_names_is_said(tmp_path, capsys):
    path = tmp_path / "d1.csv"
    path.write_text("1, 2, 3\n4, 5, 6\n")
    sdata.table(str(path))
    out = capsys.readouterr().out
    assert 'every column name in "d1.csv" is a number (1, 2, 3)' in out
    assert 'column_names=["a", "b", "c"]' in out


def test_column_names_keep_the_first_line_as_a_row(tmp_path, capsys):
    path = tmp_path / "d1.csv"
    path.write_text("1, 2, 3\n4, 5, 6\n")
    table = sdata.table(str(path), column_names=["a", "b", "c"])
    assert table.count_rows() == 2
    assert "every column name" not in capsys.readouterr().out


def test_ordinary_names_give_no_note(tmp_path, capsys):
    path = tmp_path / "m.csv"
    path.write_text("x,2020\n1,2\n")
    sdata.table(str(path))
    assert "every column name" not in capsys.readouterr().out


# ---------------------------------------------------------------- SciPy: break_down unpacks the parts
def test_svd_parts_unpack_in_scipys_order(capsys):
    from scipy import linalg

    values = [[1, 2, 3], [4, 5, 6]]
    U, s, Vt = sdata.number_grid(values).break_down(test_method="svd")
    u, ss, vh = linalg.svd(np.array(values, dtype=float), full_matrices=False)
    assert np.allclose(np.abs(U.as_numpy()), np.abs(u))
    assert np.allclose(s.as_numpy(), ss)
    assert np.allclose(np.abs(Vt.as_numpy()), np.abs(vh))
    assert "U, s, Vt = grid.break_down()" in capsys.readouterr().out


def test_break_down_parts_are_still_a_dict_by_name():
    parts = sdata.number_grid([[4, 2], [2, 3]]).break_down(test_method="qr")
    assert list(parts.keys()) == ["Q", "R"]
    assert set(parts) != {"Q", "R"}  # going through it gives the parts, as unpacking does
    assert parts["Q"].find_shape() == (2, 2)
    assert {k: v.find_shape() for k, v in parts.items()} == {"Q": (2, 2), "R": (2, 2)}


# ---------------------------------------------------------------- SciPy: percent or share
def test_find_percentile_of_a_share_stops_and_shows_both_readings():
    dist = sdata.distribution("normal")
    with pytest.raises(SimplydataError) as found:
        dist.find_percentile(0.5)
    text = str(found.value)
    assert "could mean two things" in text
    assert "find_cut_off(with_chance_below=0.005)" in text
    assert "find_percentile(50)" in text
    assert "-2.58" in text and ": 0" in text


def test_find_percentile_with_percents_still_works(capsys):
    dist = sdata.distribution("normal")
    assert dist.find_percentile(50) == pytest.approx(0)
    assert dist.find_percentile(1) == pytest.approx(-2.326348, abs=1e-6)
    assert dist.find_cut_off(with_chance_below=0.005) == pytest.approx(-2.575829, abs=1e-6)


# ---------------------------------------------------------------- SciPy: comb order
def test_count_ways_to_choose_in_scipys_order_is_read_with_a_note(capsys):
    assert sdata.count_ways_to_choose(10, 3) == 120
    out = capsys.readouterr().out
    assert "Read as picking 3 out of 10" in out and "count_ways_to_choose(3, out_of=10)" in out
    assert sdata.count_ways_to_order(10, 3) == 720


def test_count_ways_by_name_keeps_its_meaning_with_a_note(capsys):
    assert sdata.count_ways_to_choose(3, out_of=10) == 120
    assert sdata.count_ways_to_choose(10, out_of=3) == 0
    assert "only 3 to pick from" in capsys.readouterr().out


# ---------------------------------------------------------------- SciPy: a fresh draw unless with_seed=
def test_random_numbers_differ_without_a_seed(capsys):
    dist = sdata.distribution("normal")
    first = dist.make_random_numbers(how_many=5).as_numpy()
    second = dist.make_random_numbers(how_many=5).as_numpy()
    assert not np.array_equal(first, second)
    assert "no seed, so different every time" in capsys.readouterr().out


def test_random_numbers_repeat_with_a_seed(capsys):
    dist = sdata.distribution("normal")
    assert np.array_equal(dist.make_random_numbers(how_many=5, with_seed=1).as_numpy(),
                          dist.make_random_numbers(how_many=5, with_seed=1).as_numpy())


def test_a_joint_distribution_draws_fresh_without_a_seed(capsys):
    dist = sdata.distribution("multivariate normal", averages=[0, 0], covariance=[[1, 0], [0, 1]])
    assert not np.array_equal(dist.make_random_numbers(how_many=3).as_numpy(),
                              dist.make_random_numbers(how_many=3).as_numpy())


def test_a_plain_whole_number_is_how_many_with_a_note_on_the_scipy_reading(capsys):
    # Manish, 2026-11-30: a plain number means how many, with a note (not a stop).
    drawn = sdata.distribution("normal").make_random_numbers(5, with_seed=1)
    said = capsys.readouterr().out
    assert len(drawn.as_numpy()) == 5
    assert np.array_equal(drawn.as_numpy(),
                          sdata.distribution("normal").make_random_numbers(how_many=5, with_seed=1).as_numpy())
    assert "5 is read as how many" in said and "loc=5" in said


def test_a_plain_number_that_is_not_whole_or_given_twice_still_stops():
    with pytest.raises(SimplydataError) as found:
        sdata.distribution("normal").make_random_numbers(2.5)
    assert "loc=2.5" in str(found.value)
    with pytest.raises(SimplydataError):
        sdata.distribution("normal").make_random_numbers(5, how_many=3)


# ---------------------------------------------------------------- SciPy: samples= never ignored
def test_samples_on_a_formula_test_stops_instead_of_being_ignored():
    table = sdata.table({"x": [148, 154, 158, 160, 161, 162, 166, 170, 182, 195, 236]})
    with pytest.raises(SimplydataError, match="would change nothing here"):
        table.compare_shape_to("x", "normal", test_method="dagostino", samples=9999, with_seed=1)
    with pytest.raises(SimplydataError, match="with_seed=2 would change nothing"):
        table.compare_shape_to("x", "normal", with_seed=2)


def test_shape_tests_without_samples_still_run(capsys):
    table = sdata.table({"x": [148, 154, 158, 160, 161, 162, 166, 170, 182, 195, 236]})
    result = table.compare_shape_to("x", "normal", test_method="dagostino")
    assert result.get_column("p-value").find_total() < 0.01


# ---------------------------------------------------------------- pandas: suggestions by meaning
def test_with_the_mean_suggests_average_not_median():
    with pytest.raises(SimplydataError, match='Did you mean with_the="average"'):
        sdata.get_example("school").fill_empty_cells_in("hours", with_the="mean")
    with pytest.raises(SimplydataError, match='Did you mean with_the="average"'):
        sdata.number_list([1, None, 3]).fill_empty_numbers(with_the="mean")


# ---------------------------------------------------------------- statsmodels: the baseline follows the categories
def test_explain_takes_the_first_category_as_the_baseline(capsys):
    table = sdata.get_example("school")
    table.turn_into_categories("class", in_order=["red", "blue", "green"])
    result = table.explain("marks", using=["hours", "class"])
    assert result.get_column("term") == ["(intercept)", "hours", "class (blue)", "class (green)",
                                         "class (whole column)"]
    # the fit measures are a table of their own, show="how well it fits" (approved 2026-12-01; D2a had them as rows)
    fit = table.explain("marks", using=["hours", "class"], show="how well it fits")
    assert fit.get_column("measure") == ["R squared", "adjusted R squared", "model as a whole", "AIC", "BIC", "rows"]
    assert 'class "blue" against "red"' in capsys.readouterr().out


def test_explain_without_categories_keeps_the_sorted_baseline(capsys):
    result = sdata.get_example("school").explain("marks", using=["hours", "class"])
    assert result.get_column("term")[2:4] == ["class (green)", "class (red)"]


# ---------------------------------------------------------------- SymPy: say why nothing changed; e and i
def test_make_simpler_says_when_nothing_is_simpler_and_why(capsys):
    formula = sdata.formula("sqrt(x**2)")
    formula.make_simpler()
    out = capsys.readouterr().out
    assert "No simpler form found" in out
    assert 'letters_are={"x": "positive"}' in out and "it becomes x" in out


def test_turn_into_sum_says_when_nothing_is_multiplied_out(capsys):
    sdata.formula("log(x*y)").turn_into_sum()
    out = capsys.readouterr().out
    assert "Nothing to multiply out" in out and "log(x) + log(y)" in out
    sdata.formula("x + 1").turn_into_sum()
    assert "formula.turn_into_product()" in capsys.readouterr().out


def test_e_and_i_alone_are_said_to_be_letters(capsys):
    sdata.formula("e**x")
    assert "not as Euler's number" in capsys.readouterr().out
    sdata.formula("i**2 + 1")
    assert "not as the square root of -1" in capsys.readouterr().out
    sdata.formula("exp(x)")
    assert "Note" not in capsys.readouterr().out


# ---------------------------------------------------------------- review of the batch (2026-11-30)
def test_a_row_of_a_grid_still_joins_with_a_list_or_another_row():
    rows = list(sdata.number_grid([[1, 2], [3, 4]]))
    assert rows[0] + [5] == [1, 2, 5]
    assert rows[0] + rows[1] == [1, 2, 3, 4]
    assert [5] + rows[0] == [5, 1, 2]
    with pytest.raises(SimplydataError, match=r"grid.find_total\(\)"):
        sum(sdata.number_grid([[1, 2], [3, 4]]))


def test_categories_not_in_a_to_z_order_give_the_r_line_with_those_levels(capsys):
    table = sdata.table({"g": ["b", "b", "a", "a", "c", "c", "b", "a", "c"], "y": [5, 6, 1, 2, 9, 8, 7, 1.5, 9.5]})
    table.turn_into_categories("g")  # first seen first: b < a < c
    capsys.readouterr()
    table.explain("y", using="g")
    out = capsys.readouterr().out
    assert 'as R lm(y ~ factor(g, levels = c("b", "a", "c")))' in out
    assert "lm(y ~ g)" not in out


def test_groups_in_a_to_z_order_keep_the_plain_r_line(capsys):
    table = sdata.table({"g": ["b", "b", "a", "a", "c", "c", "b", "a", "c"], "y": [5, 6, 1, 2, 9, 8, 7, 1.5, 9.5]})
    table.explain("y", using="g")
    out = capsys.readouterr().out
    assert "as R lm(y ~ g)." in out and "factor(" not in out


def test_the_list_of_options_leaves_out_a_catch_all_for_more_values():
    with pytest.raises(SimplydataError) as found:
        sdata.count_ways_to_choose(3, out_off=10)
    message = str(found.value)
    assert "Options for .count_ways_to_choose(): how_many=, out_of=" in message
    assert "more=" not in message


def test_curve_ends_of_a_distribution_without_ppf_read_the_shares_as_shares():
    from simplydata.words.curves import quantiles

    normal = sdata.distribution("normal")

    class Stand:  # a distribution-like object with neither a SciPy frozen distribution nor ppf
        def find_percentile(self, percent):
            return normal.find_percentile(percent)

        def find_cut_off(self, **chance):
            return normal.find_cut_off(**chance)

    found = quantiles(Stand(), [0.001, 0.005])
    assert found == pytest.approx([-3.0902, -2.5758], abs=1e-3)


def test_column_names_that_are_all_years_give_no_note(tmp_path, capsys):
    path = tmp_path / "yearly.csv"
    path.write_text("2020,2021\n4,5\n")
    table = sdata.table(str(path))
    assert table.count_rows() == 1
    assert "every column name" not in capsys.readouterr().out


def test_make_simpler_of_a_plain_sum_says_no_simpler_form_is_needed(capsys):
    for text in ["x + y", "2*x + 3", "x", "5"]:
        sdata.formula(text).make_simpler()
        assert "No simpler form found" not in capsys.readouterr().out, text
    sdata.formula("x**2 + y").make_simpler()
    assert "No simpler form found" in capsys.readouterr().out
