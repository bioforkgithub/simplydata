"""Numbers by position (keep_numbers_by_position, remove_numbers_by_position), replace_numbers and
number_at("last"). Every result is checked against the NumPy expression written next to it."""

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError

VALUES = [12, 15, 9, 20, 14, 30, 7, 18, 11, 25]


@pytest.fixture
def nums():
    return sdata.number_list(VALUES)


A = np.array(VALUES)


def test_keep_a_run(nums, capsys):
    nums.keep_numbers_by_position(2, to=7)
    assert "Kept the numbers at positions 2 to 7 (6 of 10 numbers)." in capsys.readouterr().out
    assert nums.as_numpy().tolist() == A[2:8].tolist()  # NumPy a[2:8]


def test_keep_every_second(nums, capsys):
    nums.keep_numbers_by_position(0, step=2)
    assert "every 2nd position from position 0 to position 9: positions 0, 2, 4, 6, 8" in capsys.readouterr().out
    assert nums.as_numpy().tolist() == A[::2].tolist()  # NumPy a[::2]


def test_keep_a_list_and_one(nums):
    nums.keep_numbers_by_position([0, 3])
    assert nums.as_numpy().tolist() == np.take(A, [0, 3]).tolist()  # NumPy np.take(a, [0, 3])
    nums.undo()
    nums.keep_numbers_by_position([3, 0])
    assert nums.as_numpy().tolist() == A[[3, 0]].tolist()
    nums.undo()
    nums.keep_numbers_by_position(4)
    assert nums.as_numpy().tolist() == [A[4]]
    nums.undo()
    nums.keep_numbers_by_position(0)  # 0 is the first, as in Python
    assert nums.as_numpy().tolist() == [A[0]]
    nums.undo()
    nums.keep_numbers_by_position(-1)  # -1 is the last, as in Python
    assert nums.as_numpy().tolist() == [A[-1]]


def test_keep_to_the_end_and_beyond(nums, capsys):
    nums.keep_numbers_by_position(7, to="last")
    assert nums.as_numpy().tolist() == A[7:].tolist()
    nums.undo()
    capsys.readouterr()
    nums.keep_numbers_by_position(7, to=98)
    assert "There are 10 numbers, so positions 7 to 9 were kept." in capsys.readouterr().out
    assert nums.as_numpy().tolist() == A[7:].tolist()


def test_positions_are_not_values(nums):
    by_position = sdata.number_list(VALUES).keep_numbers_by_position(8, to=11 - 2)
    by_value = sdata.number_list(VALUES).keep_each_number_that(is_between=[9, 10])
    assert by_position.as_numpy().tolist() == A[8:10].tolist() == [11, 25]
    assert by_value.as_numpy().tolist() == [9]


def test_remove_numbers_by_position(nums, capsys):
    nums.remove_numbers_by_position("last")
    assert "Removed the number at position 9 (1 of 10 numbers). 9 left." in capsys.readouterr().out
    assert nums.as_numpy().tolist() == np.delete(A, -1).tolist()  # NumPy np.delete(a, -1)
    nums.undo()
    nums.remove_numbers_by_position(1, step=2)
    assert nums.as_numpy().tolist() == np.delete(A, np.s_[1::2]).tolist()
    nums.undo()
    nums.remove_numbers_by_position([0, 2])
    assert nums.as_numpy().tolist() == np.delete(A, [0, 2]).tolist()


def test_undo_and_steps(nums, capsys):
    nums.keep_numbers_by_position(2, to=7)
    nums.remove_numbers_by_position(0)
    nums.show_steps()
    out = capsys.readouterr().out
    assert "1. keep the numbers at positions 2 to 7" in out and "2. remove the number at position 0" in out
    nums.undo()
    nums.undo()
    assert nums.as_numpy().tolist() == VALUES


def test_empty_numbers_keep_their_place():
    nums = sdata.number_list([1, None, 3])
    nums.keep_numbers_by_position(1, to=2)
    assert np.isnan(nums.as_numpy()[0]) and nums.as_numpy()[1] == 3


@pytest.mark.parametrize("call, message", [
    (lambda n: n.keep_numbers_by_position(), "needs which positions"),
    (lambda n: n.keep_numbers_by_position(10), "There is no position 10: positions count from 0, as in Python (0 is "
                                               "the first), so 9 is the last position (or -1)"),
    (lambda n: n.keep_numbers_by_position(-11), "There is no position -11: there are 10 numbers, so -1 is the last and "
                                                "-10 the first, as in Python (numbers.keep_last_numbers(3))"),
    (lambda n: n.keep_numbers_by_position(1.5), "whole numbers from 0 to 9, counting from 0 as in Python"),
    (lambda n: n.keep_numbers_by_position(True), "whole numbers from 0 to 9, counting from 0 as in Python"),
    (lambda n: n.keep_numbers_by_position(7, to=2), "Position 7 comes after position 2. Write the smaller first: "
                                                    "numbers.keep_numbers_by_position(2, to=7); to turn the order "
                                                    "round use numbers.reverse()"),
    (lambda n: n.keep_numbers_by_position([0, 1], step=2), "not with a list"),
    (lambda n: n.keep_numbers_by_position([1, 1]), "Position 1 is listed twice"),
    (lambda n: n.keep_numbers_by_position(11), "There is no position 11"),
    (lambda n: n.keep_numbers_by_position(above=5), "numbers.keep_each_number_that(is_above=...)"),
    (lambda n: n.remove_numbers_by_position(below=5), "numbers.remove_each_number_that(is_below=...)"),
    (lambda n: n.keep_numbers_by_position(0, too=3), "Did you mean to=?"),
    (lambda n: n.remove_numbers_by_position(0, to="last"), "That would remove every number"),
])
def test_position_errors(nums, call, message):
    with pytest.raises(SimplydataError) as info:
        call(nums)
    assert message in str(info.value)
    assert not nums._history


def test_no_numbers_to_choose_from():
    with pytest.raises(SimplydataError, match="no numbers to choose from"):
        sdata.number_list([1.0]).remove_empty_numbers().keep_each_number_that(is_above=5).keep_numbers_by_position(0)


# ---------------------------------------------------------------- number_at("last")
def test_number_at_last(nums):
    assert nums.get_number_at("last") == VALUES[-1] == A[-1]
    with pytest.raises(SimplydataError, match='or "last"'):
        nums.get_number_at("first")


# ---------------------------------------------------------------- replace_numbers
def test_replace_numbers_cap(nums, capsys):
    nums.replace_each_number_that(is_above=20, with_value=20)
    assert "Replaced 2 of 10 numbers above 20 with 20." in capsys.readouterr().out
    assert nums.as_numpy().tolist() == np.where(A > 20, 20, A).tolist()  # NumPy np.where(a > 20, 20, a)
    nums.undo()
    assert nums.as_numpy().tolist() == VALUES


def test_replace_a_missing_value_code():
    nums = sdata.number_list([3, -999, 5, -999])
    nums.replace_each_number_that(-999, with_value=None)
    a = np.array([3, -999, 5, -999], dtype=float)
    a[a == -999] = np.nan  # NumPy a[a == -999] = np.nan; pandas s.replace(-999, np.nan)
    np.testing.assert_array_equal(nums.as_numpy(), a)
    assert nums.count_empty_numbers() == 2


def test_replace_a_list_of_old_numbers():
    nums = sdata.number_list([3, -99, 5, -999])
    nums.replace_each_number_that([-99, -999], with_value=0)
    assert nums.as_numpy().tolist() == [3, 0, 5, 0]


@pytest.mark.parametrize("option, value, native", [
    ("is_above", 20, lambda a: a > 20), ("is_below", 10, lambda a: a < 10), ("is_at_least", 20, lambda a: a >= 20),
    ("is_at_most", 9, lambda a: a <= 9), ("is_equal_to", 15, lambda a: a == 15), ("is_not_equal_to", 15, lambda a: a != 15),
    ("is_between", [10, 15], lambda a: (a >= 10) & (a <= 15)), ("is_one_of", [7, 30], lambda a: np.isin(a, [7, 30])),
])
def test_replace_numbers_each_condition(nums, option, value, native):
    nums.replace_each_number_that(with_value=-1, **{option: value})
    assert nums.as_numpy().tolist() == np.where(native(A), -1, A).tolist()


def test_empty_numbers_never_match_but_is_empty_does():
    nums = sdata.number_list([1, None, 30])
    nums.replace_each_number_that(is_not_equal_to=1, with_value=0)
    out = nums.as_numpy()
    assert out[0] == 1 and np.isnan(out[1]) and out[2] == 0
    nums.replace_each_number_that(is_empty=True, with_value=5)
    assert nums.as_numpy().tolist() == [1, 5, 0]


@pytest.mark.parametrize("call, message", [
    (lambda n: n.replace_each_number_that(), "needs the number to replace, or one condition"),
    (lambda n: n.replace_each_number_that(is_above=5), "needs with_value="),
    (lambda n: n.replace_each_number_that(5, is_above=2, with_value=1), "either the old number or one condition"),
    (lambda n: n.replace_each_number_that(is_above=5, is_below=2, with_value=1), "one condition at a time"),
    (lambda n: n.replace_each_number_that(is_above=5, with_value="x"), "with_value= needs a number, or None"),
    (lambda n: n.replace_each_number_that("5", with_value=1), "The old value needs to be a number"),
    (lambda n: n.replace_each_number_that(None, with_value=1), "replace_each_number_that(is_empty=True, with_value=0)"),
    (lambda n: n.replace_each_number_that(abuve=5, with_value=1), "Did you mean is_above=?"),
])
def test_replace_numbers_errors(nums, call, message):
    with pytest.raises(SimplydataError) as info:
        call(nums)
    assert message in str(info.value)
    assert not nums._history


@pytest.mark.parametrize("name, word", [
    ("take", "keep_numbers_by_position"), ("slice", "keep_numbers_by_position"),
    ("keep_numbers_at", "keep_numbers_by_position"), ("keep_positions", "keep_numbers_by_position"),
    ("replace", "replace_each_number_that"), ("replace_values", "replace_each_number_that"),
    ("where", "replace_each_number_that"), ("clip", "replace_each_number_that"),
    ("putmask", "replace_each_number_that"),
])
def test_other_names_point_to_the_new_words(nums, name, word):
    with pytest.raises(AttributeError, match=rf"numbers\.{word}\(\)"):
        getattr(nums, name)


def test_brackets_mention_the_new_words(nums):
    # numbers[2:5] stopped with a pointer to the words until 2026-12-01; positions now count from 0 (owner's
    # decision), so [ ] indexes and slices like a Python list / NumPy array
    assert nums[2:5].as_numpy().tolist() == A[2:5].tolist() == list(nums)[2:5]
    assert nums[0] == list(nums)[0] == A[0] and nums[-1] == list(nums)[-1] == A[-1]
    with pytest.raises(SimplydataError) as info:
        nums[10]
    assert "numbers[10] is out of range: there are 10 numbers, and positions count from 0, as in Python" in str(info.value)
