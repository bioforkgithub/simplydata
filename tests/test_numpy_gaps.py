"""NumPy gaps (2026-12-06): wrong and near pointers fixed, pointers for names a word already does, and the options
and words of batches B2-B8. Every help text names the right word, and every example equals NumPy."""

from __future__ import annotations

import re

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
    # ndarray.tolist names numbers.as_numpy().tolist() as the NumPy call list(numbers) equals (a pointer test of
    # 2026-11 asks for as_numpy() there); it hands nothing over
    hand_over = HAND_OVER[1:] if typed == "ndarray.tolist" else HAND_OVER
    assert not any(phrase in out for phrase in hand_over), out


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
    ("np.average", "find_average(weights=other)"),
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


# B3: NumPy's own files (.npy, .npz), a .npy file kept on disk, and tensors by DLPack (no new name)
def test_b3_npy_round_trip_equals_numpy(tmp_path):
    path = tmp_path / "readings.npy"
    sdata.number_list([3.5, 5, None, 8]).save(str(path))
    np.testing.assert_array_equal(np.load(path), np.array([3.5, 5, np.nan, 8]))
    np.testing.assert_array_equal(np.asarray(list(sdata.number_list(str(path)))), np.load(path))
    grid_path = tmp_path / "grid.npy"
    sdata.number_grid([[1, 2], [3, 4]]).save(str(grid_path))
    np.testing.assert_array_equal(sdata.number_grid(str(grid_path)).as_numpy(), np.load(grid_path))
    assert sorted(p.name for p in tmp_path.iterdir()) == ["grid.npy", "readings.npy"]  # only the files asked for


def test_b3_a_grid_file_into_number_list_stops_with_the_word_that_reads_it(tmp_path):
    np.save(tmp_path / "grid.npy", np.ones((2, 3)))
    with pytest.raises(sdata.SimplydataError, match=r'sdata.number_grid\("grid.npy"\)'):
        sdata.number_list(str(tmp_path / "grid.npy"))
    np.save(tmp_path / "list.npy", np.ones(3))
    with pytest.raises(sdata.SimplydataError, match=r'sdata.number_list\("list.npy"\)'):
        sdata.number_grid(str(tmp_path / "list.npy"))


def test_b3_npz_is_compressed_and_values_picks_an_array(tmp_path):
    a = np.arange(24.0).reshape(2, 3, 4)
    path = tmp_path / "plate.npz"
    sdata.number_block(a).save(str(path))
    with np.load(path) as found:
        assert found.files == ["values"]
        np.testing.assert_array_equal(found["values"], a)
    import zipfile

    assert all(i.compress_type == zipfile.ZIP_DEFLATED for i in zipfile.ZipFile(path).infolist())  # J6
    np.testing.assert_array_equal(sdata.number_block(str(path), values="values").as_numpy(), a)
    np.savez(tmp_path / "two.npz", a=np.ones(3), b=np.zeros((2, 2)))
    with pytest.raises(sdata.SimplydataError, match="values= says which one"):
        sdata.number_block(str(tmp_path / "two.npz"))
    np.testing.assert_array_equal(sdata.number_block(str(tmp_path / "two.npz"), values="b").as_numpy(),
                                  np.zeros((2, 2)))


def test_b3_a_file_of_python_objects_is_never_unpickled(tmp_path):
    np.save(tmp_path / "objects.npy", np.array([{"a": 1}], dtype=object), allow_pickle=True)
    for make in (sdata.number_list, sdata.number_block):
        with pytest.raises(sdata.SimplydataError, match="could run code"):
            make(str(tmp_path / "objects.npy"))


def test_b3_npy_kept_on_disk_is_read_only_when_needed_and_never_written(tmp_path, capsys):
    pytest.importorskip("xarray")
    path = tmp_path / "big.npy"
    np.save(path, np.arange(12.0).reshape(3, 4))
    block = sdata.number_block(str(path), keep_on_disk=True)
    assert object.__getattribute__(block, "_loaded") is None and block.shape == (3, 4)
    capsys.readouterr()
    assert block.find_total() == np.load(path, mmap_mode="r").sum()
    assert "Reading" in capsys.readouterr().out
    block.add(1)
    np.testing.assert_array_equal(np.load(path), np.arange(12.0).reshape(3, 4))  # the file itself never changes


class _Tensor:
    """Stands in for a PyTorch, JAX or CuPy tensor in the computer's memory."""

    def __init__(self, a):
        self.a = a

    def __dlpack__(self, **how):
        return self.a.__dlpack__(**how)

    def __dlpack_device__(self):
        return self.a.__dlpack_device__()


class _GpuTensor(_Tensor):
    def __dlpack__(self, **how):
        raise BufferError("Can't export tensors on a device other than CPU")


def test_b3_dlpack_tensor_is_copied():
    source = np.ones((2, 2))
    block = sdata.number_block(_Tensor(source))
    np.testing.assert_array_equal(block.as_numpy(), np.from_dlpack(_Tensor(source)))
    block.add(5)
    np.testing.assert_array_equal(source, np.ones((2, 2)))  # the tensor never changes
    with pytest.raises(sdata.SimplydataError, match=r"tensor.cpu\(\)"):
        sdata.number_block(_GpuTensor(source))


@pytest.mark.parametrize("typed, says", [
    ("np.load", 'sdata.number_list("readings.npy")'),
    ("np.save", 'numbers.save("readings.npy")'),
    ("np.savez", 'block.save("plate.npz")'),
    ("np.savez_compressed", "np.savez_compressed"),
    ("np.memmap", "keep_on_disk=True"),
    ("np.from_dlpack", "sdata.number_block(tensor)"),
])
def test_b3_pointer_names_the_file_word(typed, says, capsys):
    out = _help(typed, capsys)
    assert says in out and not any(phrase in out for phrase in HAND_OVER), out


# B4: block.find_dot_product_with(over=) - the numbers' word on blocks (J2), NumPy einsum by direction names
def _blocks():
    a = np.arange(24.0).reshape(2, 3, 4)
    w = np.array([[1.0, 2.0, 3.0, 4.0], [0.5, 0.5, 0.5, 0.5], [2.0, 1.0, 0.0, 1.0]])
    block = sdata.number_block(a, directions_named=["time", "depth", "cell"])
    weights = sdata.number_block(w, directions_named=["depth", "cell"])
    return a, w, block, weights


def test_b4_total_over_two_directions_equals_tensordot_axes_2():
    a, w, block, weights = _blocks()
    np.testing.assert_allclose(list(block.find_dot_product_with(weights, over=["depth", "cell"])),
                               np.tensordot(a, w, axes=2))
    np.testing.assert_allclose(list(block.find_dot_product_with(weights)), np.tensordot(a, w, axes=2))


def test_b4_total_over_one_direction_keeps_the_other_place_by_place():
    a, w, block, weights = _blocks()
    got = block.find_dot_product_with(weights, over="depth")
    np.testing.assert_allclose(got.as_numpy(), np.einsum("tdc,dc->tc", a, w))
    assert got.find_direction_names() == ["time", "cell"]


def test_b4_named_pairs_equal_tensordot_axes_1():
    a = np.arange(6.0).reshape(2, 3)
    b = np.arange(12.0).reshape(3, 4)
    got = sdata.number_block(a, directions_named=["x", "k"]).find_dot_product_with(
        sdata.number_block(b, directions_named=["k", "y"]), over="k")
    np.testing.assert_allclose(got.as_numpy(), np.tensordot(a, b, axes=1))
    whole = sdata.number_block(a, directions_named=["x", "k"]).find_dot_product_with(
        sdata.number_block(a, directions_named=["x", "k"]))
    assert whole == pytest.approx(float(np.tensordot(a, a, axes=2)))


def test_b4_directions_that_do_not_line_up_stop_with_advice():
    block = sdata.number_block(np.ones((2, 3)), directions_named=["time", "depth"])
    other = sdata.number_block(np.ones((4,)), directions_named=["depth"])
    with pytest.raises(sdata.SimplydataError, match="show_how_it_lines_up_with"):
        block.find_dot_product_with(other, over="depth")
    with pytest.raises(sdata.SimplydataError, match="share no direction"):
        block.find_dot_product_with(sdata.number_block(np.ones(3), directions_named=["cell"]))


def test_b4_numbers_word_unchanged():
    assert sdata.number_list([1, 2, 3]).find_dot_product_with([4, 5, 6]) == 32


@pytest.mark.parametrize("typed, says", [("np.einsum", "find_dot_product_with(other_block, over=\"depth\")"),
                                         ("np.tensordot", "find_dot_product_with(other_block, over="),
                                         ("np.linalg.tensordot", "find_dot_product_with(other_block, over=")])
def test_b4_pointer_names_the_block_word(typed, says, capsys):
    out = _help(typed, capsys)
    assert says in out and not any(phrase in out for phrase in HAND_OVER), out


# B5: find_summary(by_running=) on numbers, grids and blocks (J2, J3)
def _spread(x):
    return x.max() - x.min()


def test_b5_block_summary_over_a_direction_equals_apply_along_axis():
    a = np.arange(24.0).reshape(2, 3, 4) ** 1.5
    block = sdata.number_block(a, directions_named=["hour", "row", "column"])
    for over, axis in (("hour", 0), ("row", 1), ("column", 2)):
        got = block.find_summary(by_running=_spread, over=over)
        np.testing.assert_allclose(got.as_numpy(), np.apply_along_axis(_spread, axis, a))
    got = block.find_summary(by_running=np.median, in_each="hour")
    np.testing.assert_allclose(list(got), np.median(a.reshape(2, -1), axis=1))


def test_b5_over_several_directions_joins_them_first():
    a = np.arange(24.0).reshape(2, 3, 4) ** 1.5
    block = sdata.number_block(a, directions_named=["hour", "row", "column"])
    got = block.find_summary(by_running=_spread, over=["hour", "column"])
    want = np.apply_along_axis(_spread, -1, np.moveaxis(a, [0, 2], [1, 2]).reshape(3, -1))
    np.testing.assert_allclose(list(got), want)
    np.testing.assert_allclose(list(got), np.ptp(a, axis=(0, 2)))


def test_b5_grid_and_numbers():
    g = np.array([[3.0, 9, 4], [10, 2, 7]])
    grid = sdata.number_grid(g)
    np.testing.assert_allclose(list(grid.find_summary(by_running=_spread, in_each="row")),
                               np.apply_along_axis(_spread, 1, g))
    np.testing.assert_allclose(list(grid.find_summary(by_running=_spread, in_each="column")),
                               np.apply_along_axis(_spread, 0, g))
    assert grid.find_summary(by_running=_spread) == 8.0
    assert sdata.number_list([3, 9, 4]).find_summary(by_running=_spread) == 6.0
    table = sdata.number_list([3, 9, 4]).find_summary(show=["average"])  # show= unchanged
    assert table.as_pandas()["average"].iloc[0] == pytest.approx(16 / 3)


def test_b5_empty_numbers_go_to_the_function_and_are_said(capsys):
    got = sdata.number_list([3, None, 4]).find_summary(by_running=lambda x: float(np.isnan(x).sum()))
    assert got == 1.0
    assert "went to the function as they are" in capsys.readouterr().out


@pytest.mark.parametrize("function", [lambda x: x * 2, lambda x: "text", lambda x: (1, 2)])
def test_b5_a_function_giving_more_than_one_number_stops_with_advice(function):
    block = sdata.number_block(np.ones((2, 3)), directions_named=["hour", "cell"])
    with pytest.raises(sdata.SimplydataError, match="np.apply_along_axis"):
        block.find_summary(by_running=function, over="hour")


def test_b5_one_way_at_a_time():
    with pytest.raises(sdata.SimplydataError, match="one at a time"):
        sdata.number_list([1, 2]).find_summary(show=["average"], by_running=_spread)
    with pytest.raises(sdata.SimplydataError, match="get_all_numbers"):
        sdata.number_grid([[1, 2], [3, 4]]).find_summary()


@pytest.mark.parametrize("typed", ["np.apply_along_axis", "np.apply_over_axes"])
def test_b5_pointer_names_find_summary(typed, capsys):
    out = _help(typed, capsys)
    assert "find_summary(by_running=spread" in out and not any(p in out for p in HAND_OVER), out


# B6: kinds of numbers (find_kind_of_numbers, turn_into_whole_numbers, turn_into_decimal_numbers: names accepted)
@pytest.mark.parametrize("values, words", [([3, 5, 2], "whole numbers"), ([2.5, 1.0], "decimal numbers"),
                                           (None, "yes or no")])
def test_b6_find_kind_of_numbers_follows_the_numpy_dtype(values, words):
    numbers = sdata.number_list(values) if values else sdata.number_list([1, 5]).turn_into_yes_or_no(is_above=2)
    assert numbers.find_kind_of_numbers() == words
    assert {"b": "yes or no", "i": "whole numbers", "f": "decimal numbers"}[numbers.as_numpy().dtype.kind] == words


def test_b6_biggest_and_smallest_equal_iinfo_and_finfo():
    table = sdata.number_list([3, 5]).find_kind_of_numbers(show="biggest and smallest").as_pandas()
    assert list(table.columns) == ["kind_of_numbers", "smallest", "biggest", "step_at_one", "digits_it_keeps"]
    assert table["smallest"].iloc[0] == np.iinfo(np.int64).min and table["biggest"].iloc[0] == np.iinfo(np.int64).max
    table = sdata.number_grid([[1.5, 2.0]]).find_kind_of_numbers(show="biggest and smallest").as_pandas()
    assert table["biggest"].iloc[0] == np.finfo(np.float64).max
    with pytest.raises(sdata.SimplydataError, match="no biggest and smallest"):
        sdata.number_list([1, 5]).turn_into_yes_or_no(is_above=2).find_kind_of_numbers(show="biggest and smallest")


# kind-columns (2026-12-08): step_at_one (NumPy finfo eps) and digits_it_keeps (finfo precision)
def test_kind_columns_equal_finfo_eps_and_precision():
    numbers = sdata.number_list([1.5, 2.0])
    table = numbers.find_kind_of_numbers(show="biggest and smallest").as_pandas()
    assert list(table.columns) == ["kind_of_numbers", "smallest", "biggest", "step_at_one", "digits_it_keeps"]
    kind = numbers.as_numpy().dtype.type
    info = np.finfo(kind)
    assert table["step_at_one"].iloc[0] == float(info.eps) == float(np.spacing(kind(1)))
    assert table["digits_it_keeps"].iloc[0] == info.precision


def test_kind_columns_are_empty_for_whole_numbers_as_iinfo_has_neither(capsys):
    table = sdata.number_list([3, 5]).find_kind_of_numbers(show="biggest and smallest").as_pandas()
    assert list(table.columns) == ["kind_of_numbers", "smallest", "biggest", "step_at_one", "digits_it_keeps"]
    assert not hasattr(np.iinfo(np.int64), "eps") and not hasattr(np.iinfo(np.int64), "precision")
    assert table["step_at_one"].isna().all() and table["digits_it_keeps"].isna().all()
    assert "step_at_one and digits_it_keeps are empty" in capsys.readouterr().out


def test_b6_whole_and_decimal_numbers_equal_astype_and_undo():
    numbers = sdata.number_list([2.0, 3.0, 7.0])
    numbers.turn_into_whole_numbers()
    np.testing.assert_array_equal(numbers.as_numpy(), np.array([2.0, 3.0, 7.0]).astype(np.int64))
    assert numbers.as_numpy().dtype == np.int64
    numbers.undo()
    assert numbers.as_numpy().dtype == np.float64
    numbers.turn_into_whole_numbers().turn_into_decimal_numbers()
    assert numbers.as_numpy().dtype == np.float64
    yes_no = sdata.number_list([1, 5]).turn_into_yes_or_no(is_above=2).turn_into_whole_numbers()
    np.testing.assert_array_equal(yes_no.as_numpy(), np.array([False, True]).astype(np.int64))
    block = sdata.number_block(np.arange(6).reshape(2, 3)).turn_into_decimal_numbers()
    assert block.as_numpy().dtype == np.float64


@pytest.mark.parametrize("values, says", [([2.6], "round_to"), ([2.0, None], "is_empty=True"),
                                          ([float("inf")], "is_=\"infinite\"")])
def test_b6_whole_numbers_refuse_to_guess(values, says):
    with pytest.raises(sdata.SimplydataError, match=re.escape(says)):
        sdata.number_list(values).turn_into_whole_numbers()


@pytest.mark.parametrize("typed, says", [("ndarray.astype", "turn_into_whole_numbers()"),
                                         ("np.astype", "turn_into_decimal_numbers()"),
                                         ("ndarray.dtype", "find_kind_of_numbers()"),
                                         ("np.int64", "turn_into_whole_numbers()"), ("np.int_", "turn_into_whole"),
                                         ("np.intp", "turn_into_whole"), ("np.longlong", "turn_into_whole"),
                                         ("np.float64", "turn_into_decimal_numbers()"), ("np.double", "decimal"),
                                         ("np.finfo", "show=\"biggest and smallest\""),
                                         ("np.iinfo", "show=\"biggest and smallest\"")])
def test_b6_pointer_names_the_kind_words(typed, says, capsys):
    out = _help(typed, capsys)
    # ndarray.dtype also names numbers.as_numpy().dtype, NumPy's own name (a pointer test of 2026-11 asks for it)
    hand_over = HAND_OVER[1:] if typed == "ndarray.dtype" else HAND_OVER
    assert says in out and not any(phrase in out for phrase in hand_over), out


# B7: find_memory_used (name accepted) on numbers, grids, blocks (kept on disk: not read) and tables (J11)
def test_b7_memory_used_equals_nbytes():
    grid = sdata.number_grid(rows=30, columns=40, filled_with=0)
    assert grid.find_memory_used() == grid.as_numpy().nbytes
    assert sdata.number_list([1, 2, 3]).find_memory_used() == np.array([1, 2, 3]).nbytes


def test_b7_a_block_kept_on_disk_is_not_read(tmp_path):
    pytest.importorskip("xarray")
    np.save(tmp_path / "big.npy", np.arange(12.0).reshape(3, 4))
    block = sdata.number_block(str(tmp_path / "big.npy"), keep_on_disk=True)
    assert block.find_memory_used() == np.load(tmp_path / "big.npy").nbytes
    assert block.find_kind_of_numbers() == "decimal numbers"
    assert object.__getattribute__(block, "_loaded") is None


@pytest.mark.parametrize("fast", [False, True])
def test_b7_table_memory_is_each_engines_own_count(fast, capsys):
    table = sdata.table(sdata.get_example("marks"), fast=fast)
    got = table.find_memory_used()
    if fast:
        assert got == table.as_polars().estimated_size() and "Polars estimated_size()" in capsys.readouterr().out
    else:
        assert got == table.as_pandas().memory_usage(deep=True).sum()
        assert "pandas memory_usage(deep=True)" in capsys.readouterr().out


@pytest.mark.parametrize("typed, says", [("ndarray.nbytes", "find_memory_used()"),
                                         ("ndarray.itemsize", "find_memory_used()"),
                                         ("pd.DataFrame.memory_usage", "table.find_memory_used()"),
                                         ("pl.DataFrame.estimated_size", "table.find_memory_used()")])
def test_b7_pointer_names_find_memory_used(typed, says, capsys):
    out = _help(typed, capsys)
    assert says in out and "left to the library" not in out, out


# B8: find_number_fact("written in base", base=) (the value accepted), NumPy base_repr / binary_repr
@pytest.mark.parametrize("base", [2, 3, 8, 16, 36])
def test_b8_written_in_base_equals_base_repr(base):
    values = [5, -5, 255, 0, 1234567]
    table = sdata.number_list(values).find_number_fact("written in base", base=base).as_pandas()
    assert list(table.columns) == ["number", "answer"]
    assert list(table["answer"]) == [np.base_repr(v, base) for v in values]
    if base == 2:
        assert list(table["answer"]) == [np.binary_repr(v) for v in values]


@pytest.mark.parametrize("values, options, says", [([2.5], {"base": 2}, "whole numbers only"),
                                                    ([5], {"base": 1}, "from 2 to 36"),
                                                    ([5], {"base": 37}, "from 2 to 36"),
                                                    ([5], {}, "needs base="),
                                                    ([5], {"base": 2, "modulo": 3}, "does not go with")])
def test_b8_written_in_base_stops_with_advice(values, options, says):
    with pytest.raises(sdata.SimplydataError, match=says):
        sdata.number_list(values).find_number_fact("written in base", **options)


def test_b8_written_in_base_on_both_engines():
    got = sdata.number_list([5, 6]).find_number_fact("written in base", base=2, fast=True)
    assert list(got.as_pandas()["answer"]) == ["101", "110"]


@pytest.mark.parametrize("typed", ["np.base_repr", "np.binary_repr"])
def test_b8_pointer_names_the_fact(typed, capsys):
    out = _help(typed, capsys)
    assert 'find_number_fact("written in base", base=2)' in out and "left to the library on purpose" not in out, out


# Review fixes (2026-12-06): each test fails on b4d8598
@pytest.mark.parametrize("name", ["allow_pickle", "file"])
def test_fix1_npz_of_an_array_named_like_a_numpy_option_keeps_the_numbers(name, tmp_path, capsys):
    a = np.arange(6.0).reshape(2, 3)
    np.save(tmp_path / f"{name}.npy", a)
    block = sdata.number_block(str(tmp_path / f"{name}.npy"))
    block.save(str(tmp_path / "out.npz"))
    with np.load(tmp_path / "out.npz") as saved:
        assert saved.files == ["values"]
        np.testing.assert_array_equal(saved["values"], a)
    assert 'as the array "values"' in capsys.readouterr().out


@pytest.mark.parametrize("values", [[2.0 ** 63, 1.0], [-(2.0 ** 64)], [2.0 ** 64]])
def test_fix2_decimals_beyond_int64_stop_and_never_wrap(values):
    with pytest.raises(sdata.SimplydataError, match="beyond the 64-bit"):
        sdata.number_list(values).turn_into_whole_numbers()
    assert sdata.number_list([-(2.0 ** 63)]).turn_into_whole_numbers().as_numpy()[0] == np.iinfo(np.int64).min


def test_fix2_unsigned_whole_numbers_above_int64_stop_and_never_wrap(tmp_path):
    np.save(tmp_path / "u64.npy", np.array([2 ** 64 - 1, 5], dtype=np.uint64))
    with pytest.raises(sdata.SimplydataError, match="beyond the 64-bit"):
        sdata.number_list(str(tmp_path / "u64.npy")).turn_into_whole_numbers()
    np.save(tmp_path / "small.npy", np.array([7, 5], dtype=np.uint64))
    got = sdata.number_list(str(tmp_path / "small.npy")).turn_into_whole_numbers().as_numpy()
    np.testing.assert_array_equal(got, np.array([7, 5], dtype=np.uint64).astype(np.int64))


def test_fix3_npy_kept_on_disk_with_empty_values_says_the_same_before_and_after_reading(tmp_path, capsys):
    pytest.importorskip("xarray")
    path = str(tmp_path / "level.npy")
    np.save(path, np.array([[1, -999], [3, 4]], dtype=np.int16))
    lazy = sdata.number_block(path, keep_on_disk=True, empty_values=[-999])
    eager = sdata.number_block(path, empty_values=[-999])
    capsys.readouterr()

    def kind_and_memory(block):
        block.find_kind_of_numbers()
        block.find_memory_used()
        return capsys.readouterr().out.replace(". The numbers are still in their file: this is what they will take "
                                               "once read", "")

    before = kind_and_memory(lazy)
    numbers = lazy.as_numpy()
    capsys.readouterr()  # the reading sentences
    after = kind_and_memory(lazy)
    assert before == after == kind_and_memory(eager), (before, after)
    assert numbers.dtype == eager.as_numpy().dtype == np.float64
    np.testing.assert_array_equal(numbers, eager.as_numpy())


@pytest.mark.parametrize("file_name, make", [("UP.NPY", lambda: sdata.number_list([1.0, 2.0])),
                                             ("UPZ.NPZ", lambda: sdata.number_list([1.0, 2.0])),
                                             ("GRID.NPY", lambda: sdata.number_grid([[1.0, 2.0], [3.0, 4.0]])),
                                             ("BLOCK.NPZ", lambda: sdata.number_block(np.ones((2, 2, 2))))])
def test_fix4_upper_case_endings_write_exactly_the_name_given(file_name, make, tmp_path, capsys):
    numbers = make()
    numbers.save(str(tmp_path / file_name))
    assert [p.name for p in tmp_path.iterdir()] == [file_name]
    assert f"to {file_name}" in capsys.readouterr().out
    loaded = np.load(tmp_path / file_name)
    got = loaded[loaded.files[0]] if file_name.endswith(".NPZ") else loaded
    np.testing.assert_array_equal(got, numbers.as_numpy())


def test_fix6_own_summary_keeps_the_numbers_kind_as_apply_along_axis():
    g = np.array([[1, 5], [2, 8]])
    got = sdata.number_grid(g).find_summary(by_running=_spread, in_each="row").as_numpy()
    want = np.apply_along_axis(_spread, 1, g)
    np.testing.assert_array_equal(got, want)
    assert got.dtype == want.dtype
    block = sdata.number_block(np.arange(24).reshape(2, 3, 4), directions_named=["hour", "row", "column"])
    got = block.find_summary(by_running=_spread, over="hour").as_numpy()
    assert got.dtype == np.apply_along_axis(_spread, 0, np.arange(24).reshape(2, 3, 4)).dtype
    big = 2 ** 53 + 1
    answer = sdata.number_list([big, 1]).find_summary(by_running=lambda x: x[0])
    assert answer == big and isinstance(answer, int)


def test_fix7_one_list_in_a_list_counts_as_together_with_that_list():
    x = sdata.number_list([1, 2, 3, 4, 5, 6])
    y = [6, 5, 4, 3, 2, 1]
    one = x.count_in_bins(edges=2, together_with=y)
    listed = x.count_in_bins(edges=2, together_with=[y])
    assert type(one) is type(listed)
    np.testing.assert_array_equal(one.as_numpy(), listed.as_numpy())
    listed = x.count_in_bins(edges=2, together_with=[y], other_edges=[3])
    np.testing.assert_array_equal(listed.as_numpy(), x.count_in_bins(edges=2, together_with=y, other_edges=3)
                                  .as_numpy())


def test_fix8_wrong_shaped_weights_say_the_shapes():
    grid = sdata.number_grid([[1.0, 2.0], [3.0, 4.0]])
    with pytest.raises(sdata.SimplydataError, match=re.escape("(2, 2)")) as error:
        grid.find_average(weights=[1, 2, 3, 4])
    assert "(4,)" in str(error.value)


@pytest.mark.parametrize("make, ndim", [(sdata.number_list, 1), (sdata.number_grid, 2)])
def test_fix9_yes_or_no_from_a_npy_file_follows_the_rule_for_a_numpy_list(make, ndim, tmp_path):
    values = np.array([True, False]) if ndim == 1 else np.array([[True, False], [False, True]])
    np.save(tmp_path / "yes_no.npy", values)
    outcomes = []
    for given in (values, str(tmp_path / "yes_no.npy")):
        try:
            outcomes.append(("works", make(given).as_numpy().dtype.kind))
        except Exception as error:  # the same kind of stop, with the same advice
            outcomes.append((type(error).__name__, "not True/False" in str(error)))
    assert outcomes[0] == outcomes[1], outcomes
