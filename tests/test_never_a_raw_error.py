"""Rule 4 of the behaviour method: never a raw Python error (usability fix batch F1, 2026-11-30).

Every word of a table, a list of numbers, a grid of numbers, a block of numbers and a chart is called with the
things a learner may hand over by mistake: nothing, a list, a range, None, a number where a name is wanted, and an
object of a kind no word takes. A word may work, or stop with a simplydata message in plain words; a raw Python
error (TypeError, AttributeError, KeyError, ValueError, IndexError ...) must never come out of it. Each object is
made afresh for each call, so one call never changes what the next one sees. The whole run takes a few seconds.
"""

from __future__ import annotations

import contextlib
import io
import webbrowser

import matplotlib.pyplot as plt
import pytest

import simplydata as sdata
from simplydata import SimplydataError

WRONG_INPUTS = {"nothing": (), "a list": ([1, 2],), "a range": (range(3),), "None": (None,), "a number": (3.5,),
                "an object": (object(),)}


def _quiet(make):
    with contextlib.redirect_stdout(io.StringIO()):
        return make()


def _table():
    return _quiet(lambda: sdata.table(sdata.get_example("marks")))


MAKERS = {
    "table": _table,
    "numbers": lambda: sdata.number_list([3.0, 5.0, 2.0, 8.0, 7.0, 1.0]),
    "grid": lambda: sdata.number_grid([[1.0, 2.0, 3.0], [4.0, 5.0, 7.0], [2.0, 0.5, 1.5]]),
    "block": lambda: sdata.number_block([[[1.0, 2.0], [3.0, 4.0]], [[5.0, 6.0], [7.0, 8.5]]]),
    "chart": lambda: _quiet(lambda: _table().start_chart()),
}


def _words(kind):
    obj = MAKERS[kind]()
    return sorted(n for n in dir(type(obj)) if not n.startswith("_") and callable(getattr(type(obj), n, None)))


@pytest.fixture
def no_windows(monkeypatch, tmp_path):
    """No web page opens and every file a word might save goes to a temporary folder."""
    def refuse(*args, **kwargs):
        raise AssertionError("a word tried to open a web browser")

    monkeypatch.setattr(webbrowser, "open", refuse)
    monkeypatch.setattr(webbrowser, "open_new", refuse)
    monkeypatch.setattr(webbrowser, "open_new_tab", refuse)
    monkeypatch.chdir(tmp_path)
    yield
    plt.close("all")


# words that open a web browser when they work (called with nothing they work, which is right): they are called
# with the wrong inputs only, never with nothing
OPENS_A_PAGE = {("chart", "show_in_web_page")}


@pytest.mark.parametrize("kind", sorted(MAKERS))
def test_no_word_lets_a_raw_python_error_out(kind, no_windows):
    raw = []
    words = _words(kind)
    assert len(words) > 50  # the words were found
    for word in words:
        for label, args in WRONG_INPUTS.items():
            if (kind, word) in OPENS_A_PAGE and not args:
                continue
            obj = MAKERS[kind]()
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    getattr(obj, word)(*args)
            except SimplydataError as error:
                assert str(error).strip(), f"{kind}.{word}({label}) stopped with an empty message"
            except Exception as error:  # noqa: BLE001 - this is what the test looks for
                raw.append(f"{kind}.{word}({label}): {type(error).__name__}: {str(error)[:120]}")
            finally:
                plt.close("all")
    assert not raw, "raw Python errors:\n" + "\n".join(raw)


def test_a_missing_value_is_said_in_plain_words():
    table = _table()
    # find_median_of() with no column is every number column, as find_average_of() (D9, approved 2026-11-30;
    # owner's decision 2026-12-02, rank 4), so it no longer stops
    medians = _quiet(lambda: table.find_median_of()).as_pandas()
    averages = _quiet(lambda: table.find_average_of()).as_pandas()
    assert list(medians.columns) == list(averages.columns) == ["hours", "marks", "height"]
    with pytest.raises(SimplydataError) as found:
        table.rename_column()
    assert "rename_column()" in str(found.value)


def test_one_value_too_many_is_said_in_plain_words():
    table = _table()
    with pytest.raises(SimplydataError) as found:
        table.as_list([1, 2])
    assert str(found.value) == ".as_list() takes nothing in its brackets (it got [1, 2]).\nFor example:  table.as_list()"
    with pytest.raises(TypeError):  # still the TypeError Python tools expect for a wrong call
        table.as_list([1, 2])


def test_a_value_given_twice_is_said_in_plain_words():
    numbers = sdata.number_list([1.0, 2.0])
    with pytest.raises(SimplydataError, match="got other twice: once in its place and once as other="):
        numbers.convolve_with([1, 2], other=[1, 2])


def test_save_needs_a_file_name_in_quotes(no_windows):
    with pytest.raises(SimplydataError, match=r'(?s)\.save\(\) needs the file name in quotes.*table\.save\("clean\.xlsx"\)'):
        _table().save(None)
    with pytest.raises(SimplydataError, match=r'numbers\.save\("readings\.csv"\)'):
        sdata.number_list([1.0]).save(["a.csv"])
    with pytest.raises(SimplydataError, match=r'chart\.save\("marks\.png"\)'):
        _quiet(lambda: _table().start_chart()).save(3.5)
