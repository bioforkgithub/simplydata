"""NumPy gaps (2026-12-06): wrong and near pointers fixed, pointers for names a word already does, and the options
and words of batches B2-B8. Every help text names the right word, and every example equals NumPy."""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata

HAND_OVER = ("as_numpy()", "left to the library", "coming later")


def _help(typed, capsys):
    sdata.help(typed)
    return " ".join(capsys.readouterr().out.split())


# step 0: wrong and near pointers (each fails on 42f36b4)
@pytest.mark.parametrize("typed, says, not_says", [
    ("np.choose", "get_numbers_from_each_row_at(columns=picks)", "count_ways_to_choose"),
    ("np.fromstring", '"3 5 2 8".split()', None),
    ("np.roots", "find_roots()", 'sdata.solve("x**3'),
    ("np.var", "ddof=1", "** 2"),
    ("np.nanvar", 'find_summary(show=["variance"])', "** 2"),
    ("ndarray.var", 'find_summary(show=["variance"])', "find_variance"),
    ("np.linalg.eig", 'break_down(test_method="diagonal form")', None),
    ("np.linalg.eigh", 'break_down(test_method="diagonal form")', None),
    ("np.fromregex", "np.fromregex(", "readings.txt"),
    ("np.unravel_index", "np.unravel_index(position, grid.shape)", "is_above=30)."),
    ("np.ravel_multi_index", "np.ravel_multi_index((rows, columns), grid.shape)", None),
    ("np.fft.hfft", "np.fft.hfft(half_spectrum)", "the conjugate of rfft"),
    ("np.fft.ihfft", "np.fft.ihfft(numbers.as_numpy())", "the conjugate of rfft"),
    ("np.linalg.tensorsolve", "np.linalg.tensorsolve(block.as_numpy(), b)", "on a grid made with"),
])
def test_step0_pointer_names_the_right_word(typed, says, not_says, capsys):
    out = _help(typed, capsys)
    assert says in out and (not_says is None or not_says not in out), out


@pytest.mark.parametrize("typed", ["np.fromregex", "np.unravel_index", "np.ravel_multi_index", "np.fft.hfft",
                                   "np.fft.ihfft", "np.linalg.tensorsolve", "np.linalg.tensorinv"])
def test_step0_hand_overs_say_why(typed, capsys):
    assert "left to the library on purpose" in _help(typed, capsys)


def test_step0_choose_pointer_equals_numpy():
    first, second, third, picks = [1, 2, 3, 4], [100, 200, 300, 400], [10, 20, 30, 40], [0, 1, 2, 1]
    got = sdata.number_grid([first, second, third]).swap_rows_and_columns().get_numbers_from_each_row_at(columns=picks)
    np.testing.assert_array_equal(np.asarray(list(got)), np.choose(picks, [first, second, third]))


def test_step0_fromstring_pointer_equals_numpy():
    got = sdata.number_list([float(x) for x in "3 5 2 8".split()])
    np.testing.assert_array_equal(np.asarray(list(got)), np.array([3, 5, 2, 8], dtype=float))


def test_step0_roots_pointer_equals_numpy():
    roots = sdata.polynomial("from numbers", numbers=[1, 0, -2]).find_roots()
    np.testing.assert_allclose(sorted(roots.as_pandas()["root"]), sorted(np.roots([1, 0, -2]).real), atol=1e-12)


def test_step0_variance_pointer_equals_numpy_with_ddof_1():
    values = [3, 5, 2, 8, None]
    got = sdata.number_list(values).find_summary(show=["variance"]).as_pandas()["variance"].iloc[0]
    assert got == pytest.approx(np.nanvar(np.array(values, dtype=float), ddof=1))


def test_step0_eig_pointer_gives_numpy_vectors_and_values():
    grid = [[2.0, 1.0], [1.0, 3.0]]
    parts = sdata.number_grid(grid).break_down(test_method="diagonal form")
    values, vectors = np.linalg.eig(np.array(grid))
    got_values = np.diag(parts["D"].as_numpy())
    order, got_order = np.argsort(values.real), np.argsort(got_values)
    np.testing.assert_allclose(got_values[got_order], values.real[order])
    got_vectors = parts["P"].as_numpy()[:, got_order]
    want = vectors.real[:, order]
    np.testing.assert_allclose(np.abs(got_vectors), np.abs(want), atol=1e-12)  # equal up to sign


# B1: pointers to words that already do the job (the names leave their 2026-11-28 LEAVE / LATER lists, J10)
@pytest.mark.parametrize("typed, says", [
    ("ndarray.choose", "get_numbers_from_each_row_at(columns=picks)"),
    ("ndarray.tolist", "list(numbers)"),
    ("np.recarray", "sdata.table(record_array)"),
    ("np.record", "sdata.table(record_array)"),
    ("np.iscomplexobj", "always real numbers"),
    ("np.isrealobj", "isrealobj always True"),
    ("np.sort_complex", "numbers.sort()"),
    ("np.datetime64", 'make_run_of_dates("2026-01-01", how_many=1)'),
    ("np.timedelta64", 'by_subtracting=["end", "start"], counted_in="days"'),
    ("np.datetime_as_string", 'turn_into_text("time", written_like="31.12.2026")'),
    ("np.trim_zeros", "keep_numbers_by_position(inside[0], to=inside[-1])"),
    ("np.bool", "turn_into_yes_or_no(is_above=20)"),
    ("np.bool_", "turn_into_yes_or_no(is_above=20)"),
    ("np.True_", "True and False"),
    ("np.False_", "True and False"),
    ("np.shape", "block.shape"),
    ("np.histogram2d", "np.histogram2d"),
    ("np.fliplr", 'reverse(over="column")'),
    ("np.corrcoef", "numbers.find_correlation_with(other_numbers)"),
    ("np.zeros_like", "number_block(like=block"),
])
def test_b1_pointer_names_the_word_and_hands_nothing_over(typed, says, capsys):
    out = _help(typed, capsys)
    assert says in out, out
    assert not any(phrase in out for phrase in HAND_OVER), out


def test_b1_tolist_pointer_equals_numpy():
    got = list(sdata.number_list([1.5, 2.0]))
    assert got == np.array([1.5, 2.0]).tolist() and all(type(x) is float for x in got)
    assert list(sdata.number_grid([[1, 2], [3, 4]])) == np.array([[1, 2], [3, 4]]).tolist()


@pytest.mark.parametrize("fast", [False, True])
def test_b1_record_array_pointer_gives_a_table_on_both_engines(fast):
    record = np.rec.array([(1, 2.5), (2, 3.5)], names="id,value")
    got = sdata.table(record, fast=fast).as_pandas()
    assert list(got.columns) == ["id", "value"]
    np.testing.assert_array_equal(got["id"].to_numpy(), record["id"])
    np.testing.assert_array_equal(got["value"].to_numpy(), record["value"])


def test_b1_trim_zeros_pointer_equals_numpy():
    values = [0, 0, 1, 2, 0, 3, 0]
    numbers = sdata.number_list(values)
    inside = numbers.find_positions_where(is_not_equal_to=0)
    got = numbers.keep_numbers_by_position(inside[0], to=inside[-1])
    np.testing.assert_array_equal(np.asarray(list(got)), np.trim_zeros(np.array(values)))


def test_b1_trim_zeros_pointer_on_only_zeros_stops_with_a_plain_sentence():
    inside = sdata.number_list([0, 0, 0]).find_positions_where(is_not_equal_to=0)
    with pytest.raises(Exception) as info:
        inside[0]
    assert "Traceback" not in str(info.value)


def test_b1_bool_pointer_equals_numpy():
    values = [10, 25, 30]
    got = sdata.number_list(values).turn_into_yes_or_no(is_above=20)
    np.testing.assert_array_equal(np.asarray(list(got)), np.array(values) > 20)


def test_b1_shape_and_complex_pointers_equal_numpy():
    numbers = sdata.number_list([1.0, 2.0, 3.0])
    assert numbers.shape == np.shape(np.array([1.0, 2.0, 3.0]))
    assert not np.iscomplexobj(numbers.as_numpy()) and np.isrealobj(numbers.as_numpy())
    assert not any(numbers.turn_into_yes_or_no(is_="complex"))
    np.testing.assert_array_equal(np.asarray(list(sdata.number_list([3.0, 1.0, 2.0]).sort())),
                                  np.sort_complex(np.array([3.0, 1.0, 2.0])).real)


def test_b1_moved_names_left_their_lists():
    from simplydata._hand_over_decisions import DECISIONS

    listed = {(space, name) for _, space, _, names in DECISIONS for name in names.split()}
    moved = {("ndarray", "choose"), ("ndarray", "tolist"), ("numpy", "trim_zeros"), ("numpy", "datetime64"),
             ("numpy", "datetime_as_string"), ("numpy", "timedelta64"), ("numpy", "histogram2d"),
             ("numpy", "iscomplexobj"), ("numpy", "isrealobj"), ("numpy", "sort_complex")}
    assert not moved & listed


# B2: options a sibling already has (no new name)
def test_b2_weighted_average_equals_numpy_and_skips_empties():
    assert sdata.number_list([1, 2, 3]).find_average(weights=[1, 2, 1]) == pytest.approx(
        np.average([1, 2, 3], weights=[1, 2, 1]))
    got = sdata.number_list([12, None, 9, 20, 14]).find_average(weights=[1, 2, 1, None, 2])
    assert got == pytest.approx(np.average([12, 9, 14], weights=[1, 1, 2]))
    grid = sdata.number_grid([[1, 2], [3, 4]])
    np.testing.assert_allclose(list(grid.find_average(weights=[[1, 3], [1, 1]], in_each="row")),
                               np.average([[1, 2], [3, 4]], weights=[[1, 3], [1, 1]], axis=1))
    np.testing.assert_allclose(list(grid.find_average(weights=[[1, 3], [1, 1]], in_each="column")),
                               np.average([[1, 2], [3, 4]], weights=[[1, 3], [1, 1]], axis=0))
    assert sdata.number_list([1, 2, 3]).find_average() == 2  # without weights= unchanged


@pytest.mark.parametrize("weights, says", [([1, 2], "one weight for each number"), ([-1, 1, 1], "below 0"),
                                           ([0, 0, 0], "add up to 0")])
def test_b2_weighted_average_stops_with_advice(weights, says):
    with pytest.raises(sdata.SimplydataError, match=says):
        sdata.number_list([1, 2, 3]).find_average(weights=weights)


@pytest.mark.parametrize("keep, mode", [("overlap", "valid"), ("same", "same"), ("all", "full")])
def test_b2_convolve_without_flip_equals_numpy_correlate(keep, mode):
    a, v = [1.0, 2.0, 3.0, 0.0, 5.0], [0.0, 1.0, 0.5]
    got = sdata.number_list(a).convolve_with(v, flip=False, keep=keep)
    np.testing.assert_allclose(list(got), np.correlate(a, v, mode))
    np.testing.assert_allclose(list(sdata.number_list(a).convolve_with(v, keep=keep)), np.convolve(a, v, mode))


def test_b2_isclose_one_for_each():
    got = sdata.number_list([1.0, 2.0005, 3.0, None]).turn_into_yes_or_no(is_equal_to=[1.0, 2.0, 3.1, 4.0],
                                                                         within=0.001)
    want = np.isclose([1.0, 2.0005, 3.0, np.nan], [1.0, 2.0, 3.1, 4.0], rtol=0, atol=0.001)
    np.testing.assert_array_equal(np.asarray(list(got)), want)
    with pytest.raises(sdata.SimplydataError, match="one number for each"):
        sdata.number_list([1.0, 2.0]).turn_into_yes_or_no(is_equal_to=[1.0, 2.0, 3.0], within=0.1)
    with pytest.raises(sdata.SimplydataError, match="within= goes with is_equal_to="):
        sdata.number_list([1.0, 2.0]).turn_into_yes_or_no(is_above=1, within=0.1)


def test_b2_j5_one_for_each_is_numpy_maximum_and_minimum():
    a, b = [1, 5, 2, 8], [3, 3, 4, 4]
    got = sdata.number_list(a).replace_each_number_that(is_below=b, with_value=b)
    np.testing.assert_array_equal(np.asarray(list(got)), np.maximum(a, b))
    got = sdata.number_list(a).replace_each_number_that(is_above=b, with_value=b)
    np.testing.assert_array_equal(np.asarray(list(got)), np.minimum(a, b))
    np.testing.assert_array_equal(np.asarray(list(sdata.number_list(a).turn_into_yes_or_no(is_above=b))),
                                  np.greater(a, b))
    assert sdata.number_list(a).count_numbers_that(is_equal_to=[1, 0, 2, 0]) == 2


@pytest.mark.parametrize("values, finite", [([1.0, 2.0], True), ([1.0, float("inf")], False), ([1.0, None], False)])
def test_b2_check_if_all_numbers_finite_equals_numpy(values, finite):
    assert sdata.number_list(values).check_if_all_numbers(is_="finite") is finite
    assert finite == bool(np.isfinite(np.array(values, dtype=float)).all())


def test_b2_check_if_any_number_kind():
    assert sdata.number_list([1.0, float("inf")]).check_if_any_number(is_="infinite") is True
    assert sdata.number_list([1.0, 2.0]).check_if_any_number(is_="infinite") is False
    with pytest.raises(sdata.SimplydataError, match="is_= alone"):
        sdata.number_list([1.0]).check_if_all_numbers(is_above=0, is_="finite")


@pytest.mark.parametrize("shape", [(4, 2), (2, 2), (3, 3)])
def test_b2_change_shape_fill_number_equals_ndarray_resize(shape):
    a = np.arange(1.0, 7.0).reshape(2, 3)
    got = sdata.number_block(a.tolist()).change_shape_to(*shape, fill=0).as_numpy()
    want = a.copy()
    want.resize(shape, refcheck=False)
    np.testing.assert_array_equal(got, want)
    np.testing.assert_array_equal(sdata.number_block(a.tolist()).change_shape_to(4, 2, fill="repeat").as_numpy(),
                                  np.resize(a, (4, 2)))


def test_b2_count_in_bins_of_several_lists_equals_histogramdd():
    rng = np.random.default_rng(1)
    p, q, r = rng.normal(size=(3, 50))
    got = sdata.number_list(p).count_in_bins(edges=3, together_with=[q, r], other_edges=[4, 2])
    want, _ = np.histogramdd(np.column_stack([p, q, r]), bins=[3, 4, 2])
    np.testing.assert_array_equal(got.as_numpy(), want)
    two = sdata.number_list(p).count_in_bins(edges=3, together_with=q, other_edges=4)
    np.testing.assert_array_equal(two.as_numpy(), np.histogram2d(p, q, bins=[3, 4])[0])


@pytest.mark.parametrize("typed, says", [
    ("np.average", "find_average(weights=[1, 2, 1])"),
    ("np.correlate", "flip=False"),
    ("np.isclose", "turn_into_yes_or_no(is_equal_to=other, within=0.001)"),
    ("np.asarray_chkfinite", 'check_if_all_numbers(is_="finite")'),
    ("ndarray.resize", "fill=0"),
    ("np.resize", 'fill="repeat"'),
    ("np.histogramdd", "together_with=[second, third]"),
    ("np.maximum", "is_below=other, with_value=other"),
    ("np.minimum", "is_above=other, with_value=other"),
])
def test_b2_pointer_names_the_option(typed, says, capsys):
    out = _help(typed, capsys)
    assert says in out and not any(phrase in out for phrase in HAND_OVER), out
