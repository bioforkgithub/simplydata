"""Bugs found in the critical review of branch py2-count-from-0 (layer 2). Each test fails on 6c6e309.

Run (capped):  PYTHONPATH=F:/claude_work/worktrees/py2/src  python capped.py python -m pytest this_file -q -p no:cacheprovider
"""
import contextlib
import io

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata.table import table as make_table


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def plain(t):
    native = t._done()
    if not isinstance(native, pd.DataFrame):
        native = native.to_pandas()
    return native.reset_index(drop=True)


# 1. SERIOUS, silent: block.turn_into_table() maps the 0-based positions to labels with "- 1" left over,
#    so position 0 takes the LAST label and every label is shifted by one.
def test_block_turn_into_table_puts_each_value_next_to_its_own_labels():
    values = np.arange(6.0).reshape(2, 3)  # site x month
    block = quiet(sdata.number_block, values, directions_named=["site", "month"],
                  with_labels={"site": ["north", "south"], "month": ["Jan", "Feb", "Mar"]})
    table = quiet(block.turn_into_table).as_pandas()
    expected = pd.DataFrame({"site": ["north"] * 3 + ["south"] * 3, "month": ["Jan", "Feb", "Mar"] * 2,
                             "value": values.ravel()})
    pd.testing.assert_frame_equal(table.reset_index(drop=True), expected, check_dtype=False)


# 2. Silent: keep_rows_by_position(..., for_each_group_in=) refuses -1 only when it is a Python int.
#    A NumPy integer (or a NumPy array) slips past the check and is counted from the end of the BIGGEST group,
#    so -1 keeps one row of one group instead of the last row of each group (pandas groupby().nth(-1)).
@pytest.mark.parametrize("fast", [False, True])
@pytest.mark.parametrize("position", [np.int64(-1), np.array([-1]), range(-1, 0)], ids=["np.int64", "np.array", "range"])
def test_negative_numpy_position_in_groups_is_not_counted_from_the_biggest_group(fast, position):
    frame = pd.DataFrame({"g": list("aabbbcaac"), "x": [5, 1, 9, 9, 2, 9, 7, 0, 3]})
    t = make_table(frame, fast=fast)
    try:
        got = plain(quiet(t.keep_rows_by_position, position, for_each_group_in="g"))
    except sdata.SimplydataError:
        return  # stopping, as for a plain -1, is fine
    pd.testing.assert_frame_equal(got, frame.groupby("g").nth(-1).reset_index(drop=True))


@pytest.mark.parametrize("fast", [False, True])
def test_negative_numpy_to_in_groups_is_not_counted_from_the_biggest_group(fast):
    frame = pd.DataFrame({"g": list("aabbbcaac"), "x": [5, 1, 9, 9, 2, 9, 7, 0, 3]})
    t = make_table(frame, fast=fast)
    try:
        got = plain(quiet(t.keep_rows_by_position, 0, to=np.int64(-2), for_each_group_in="g"))
    except sdata.SimplydataError:
        return
    # to=-2 inside each group (both ends included) is nth(slice(0, -1)); the code gives rows 0..2 of every group
    pd.testing.assert_frame_equal(got, frame.groupby("g").nth(slice(0, -1)).reset_index(drop=True))


# Fixed as pandas does it: a negative position counts from the end of EACH group (groupby().nth(-1)), whatever
# kind of whole number it is, and never stops for a plain -1 either.
@pytest.mark.parametrize("fast", [False, True])
@pytest.mark.parametrize("position", [-1, np.int64(-1), np.array([-1]), range(-1, 0), [-1]],
                         ids=["int", "np.int64", "np.array", "range", "list"])
def test_negative_position_in_groups_is_nth_from_the_end_of_each_group(fast, position):
    frame = pd.DataFrame({"g": list("aabbbcaac"), "x": [5, 1, 9, 9, 2, 9, 7, 0, 3]})
    got = plain(quiet(make_table(frame, fast=fast).keep_rows_by_position, position, for_each_group_in="g"))
    pd.testing.assert_frame_equal(got, frame.groupby("g").nth(-1).reset_index(drop=True))


@pytest.mark.parametrize("fast", [False, True])
def test_negative_to_and_mixed_list_in_groups_are_nth(fast):
    frame = pd.DataFrame({"g": list("aabbbcaac"), "x": [5, 1, 9, 9, 2, 9, 7, 0, 3]})
    t = make_table(frame, fast=fast)
    got = plain(quiet(t.keep_rows_by_position, 0, to=np.int64(-2), for_each_group_in="g"))
    pd.testing.assert_frame_equal(got, frame.groupby("g").nth(slice(0, -1)).reset_index(drop=True))
    t = make_table(frame, fast=fast)
    got = plain(quiet(t.keep_rows_by_position, [0, -1], for_each_group_in="g"))
    pd.testing.assert_frame_equal(got, frame.groupby("g").nth([0, -1]).reset_index(drop=True))


def test_labelled_block_value_0_is_north_and_jan():
    block = quiet(sdata.number_block, np.arange(6.0).reshape(2, 3), directions_named=["site", "month"],
                  with_labels={"site": ["north", "south"], "month": ["Jan", "Feb", "Mar"]})
    first = quiet(block.turn_into_table).as_pandas().iloc[0]
    assert (first["site"], first["month"], first["value"]) == ("north", "Jan", 0.0)


# 7. Python consistency: what Python and NumPy accept as a position is accepted the same way.
def test_insert_numbers_at_minus_1_is_numpy_insert():
    a = np.arange(24.0).reshape(2, 3, 4)
    block = quiet(sdata.number_block, a, directions_named=["hour", "row", "column"])
    made = quiet(block.insert_numbers, 0, at_position=-1, over="row")
    assert made.as_numpy().tolist() == np.insert(a, -1, 0, axis=1).tolist()


def test_characters_from_the_end_is_a_python_slice():
    frame = pd.DataFrame({"name": ["Ahmed", "Bo", "Christina"]})
    for fast in (False, True):
        made = quiet(make_table(frame, fast=fast).add_column_with_part_of_text, "end", from_column="name",
                     characters=[-3, 10])
        assert list(plain(made)["end"]) == [n[-3:10] for n in frame["name"]]


def test_impulse_at_takes_a_numpy_whole_number():
    from scipy import signal

    wave = quiet(sdata.make_wave, "impulse", how_many=6, time_step=1, at=np.int64(2))
    assert list(wave) == signal.unit_impulse(6, 2).tolist()
    wave = quiet(sdata.make_wave, "impulse", how_many=6, time_step=1, at=-1)
    assert list(wave) == signal.unit_impulse(6, 5).tolist()


def test_out_of_range_messages_name_both_ranges():
    with pytest.raises(IndexError, match=r"from 0 to 4 \(or from -5 to -1"):
        sdata.number_list(1, 2, 3, 4, 5).get_number_at(5)
    with pytest.raises(IndexError, match=r"0 to 53, or -54 to -1"):
        sdata.get_example("marks").get_row(54)
