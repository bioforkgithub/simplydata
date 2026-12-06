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

