"""Review of branch py1 (layer 2): each test here FAILED on 5deec40 and shows one finding; they guard the fixes."""
import decimal
import operator

import pandas as pd
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError


def three():
    return sdata.table({"name": ["a", "b", "c"], "marks": [1, 2, 3]})


@pytest.mark.parametrize("word", ["keep_columns", "remove_columns", "move_columns"])
def test_a_table_given_as_column_names_is_a_friendly_stop(word):
    # 1. tables are unhashable now: rows.py _columns_chosen dict.fromkeys(...) crashes raw (was friendly on ecb5e52)
    with pytest.raises(SimplydataError):
        getattr(three(), word)(three())


def test_numbers_words_given_a_table_stop_kindly():
    # same cause elsewhere: convolve_with / find_bin_of_each / smooth / use_shapes ... raw "unhashable type: 'Table'"
    with pytest.raises(SimplydataError):
        sdata.number_list([1, 2, 3]).convolve_with("marks", three())


def test_blocks_grid_with_text_keeps_its_own_message():
    # 2. special_grids.py:107 `except ValueError` now catches to_array's SimplydataValueError and rewraps it
    with pytest.raises(SimplydataError) as caught:
        sdata.number_grid(kind="blocks", of=[[[[1, 2]], [["a", 3]]]])
    assert "do not fit together" not in str(caught.value)


def test_a_formula_changed_in_place_is_not_lost_from_a_set():
    # 3. Formula hashes by its text, but make_simpler() changes the text in place: set/dict lookups break
    f = sdata.formula("(x + 1)**2 - 1")
    try:
        found = {f}
    except TypeError:
        return  # unhashable, as a table: fine
    f.make_simpler()
    assert f in found


def test_table_equals_pandas_frame_is_a_friendly_stop():
    # 4. raw ValueError "Unable to coerce to Series" (+ Pandas4Warning); ecb5e52 gave PickingError
    df = pd.DataFrame({"name": ["a", "b", "c"], "marks": [1, 2, 3]})
    with pytest.raises(SimplydataError):
        three() == df
    with pytest.raises(SimplydataError):
        df == three()


def test_list_of_a_table_is_rows_even_after_a_keys_lookup_at_the_same_place():
    # 5. stale _KEYS_LOOKED_FOR: a keys lookup that is not dict() leaves the place set; list() at the same
    # instruction later gets (column, values) pairs
    t = three()
    out = []
    for fn in (operator.attrgetter("keys"), list):
        try:
            out.append(fn(t))
        except AttributeError:
            pass
    # since 2026-12-02 table.keys is the stop of dict(table) (no bytecode reading): list() after it still gives rows
    assert out[-1] == [{"name": "a", "marks": 1}, {"name": "b", "marks": 2}, {"name": "c", "marks": 3}]
    with pytest.raises(TypeError, match="could mean the columns or the rows"):
        out[0]()


def test_two_to_the_63_is_not_turned_negative():
    # 6. np.asarray([2**63]) is uint64 (no OverflowError), then int64: -9223372036854775808 (also on ecb5e52, but
    # _too_big claims to cover it)
    try:
        got = list(sdata.number_list([2**63]))
    except SimplydataError:
        return
    assert got[0] > 0


def test_a_whole_decimal_keeps_its_digits():
    # 7. Decimal -> float loses digits: 10**17 == Decimal(10**17 + 1) is False in Python, the int gives 0 rows
    t = sdata.table({"x": [10**17]})
    assert t.keep_rows_where("x", is_equal_to=decimal.Decimal(10**17 + 1)).count_rows() == 0


def test_a_signalling_nan_decimal_is_a_friendly_stop():
    # 8. raw ValueError "cannot convert signaling NaN to float" (ecb5e52 gave a friendly stop for is_above=)
    with pytest.raises(SimplydataError):
        three().keep_rows_where("marks", is_above=decimal.Decimal("sNaN"))


def test_get_cell_at_refuses_to_guess_when_a_name_is_both_a_row_label_and_a_column():
    # 9. one-row result whose label column holds "statistic" and that has a column "statistic": one argument
    # silently reads the column ("In the face of ambiguity, refuse the temptation to guess")
    r = sdata.table({"term": ["statistic"], "statistic": [5.0], "value": [7.0]})
    with pytest.raises(SimplydataError):
        r.get_cell_at("statistic")


# ---------------------------------------------------------------- more guards for the same fixes (review follow-up)
import itertools  # noqa: E402
import sys  # noqa: E402

COLUMNS = {"name": ["a", "b", "c"], "marks": [1, 2, 3]}


def _dict_in_a_function(t):
    return dict(t)


def test_dict_of_a_table_stops_the_same_way_in_a_function_a_comprehension_exec_and_a_trace():
    # dict(table) could mean the columns or the rows: it stops (the Zen of Python, refuse to guess). Reading the
    # caller's bytecode to give the columns failed silently on Python 3.11 under pytest's assertion rewriting
    # ({'name': 'marks'}), so it is not done; the stop is the same everywhere
    def stops(_):
        return pytest.raises(TypeError, match="could mean the columns or the rows")
    with stops(None):
        _dict_in_a_function(three())
    with stops(None):
        [dict(t) for t in [three()]]
    with stops(None):
        exec("got = dict(t)", {"t": three()})
    old = sys.gettrace()
    sys.settrace(lambda *a: None)
    try:
        with stops(None):
            dict(three())
    finally:
        sys.settrace(old)
    with stops(None):
        {}.update(three())
    t = three()  # the columns, written out as the stop shows
    assert {name: list(t.get_column(name)) for name in t.get_column_names()} == COLUMNS


def test_a_loop_target_that_unpacks_a_table_stops_and_says_how():
    with pytest.raises(TypeError) as caught:
        for a, b in [three()]:
            pass
    assert isinstance(caught.value, SimplydataError)
    assert "list(table)" in str(caught.value) and "for row in table" in str(caught.value)
    first, second, third = list(three())  # the way it shows works
    assert first == {"name": "a", "marks": 1}


def test_whole_numbers_beyond_int64_never_wrap():
    for values in ([2**64 - 1, 5], [[2**63, 1]], [-(2**63) - 1]):
        with pytest.raises(ValueError) as caught:
            sdata.number_list(values) if not isinstance(values[0], list) else sdata.number_grid(values)
        assert isinstance(caught.value, SimplydataError)


def test_decimals_keep_whole_digits_and_nan_stops_plainly():
    assert list(sdata.number_list([decimal.Decimal(10**17 + 1)])) == [10**17 + 1]
    for bad in (decimal.Decimal("NaN"), decimal.Decimal("sNaN")):
        with pytest.raises(SimplydataError):
            sdata.number_list([bad])
        with pytest.raises(SimplydataError):
            three().keep_rows_where("marks", is_above=bad)


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
def test_a_column_of_decimals_is_numbers(fast):
    t = sdata.table({"price": [decimal.Decimal("1.5"), decimal.Decimal("2.5")], "n": [decimal.Decimal(1), None]},
                    fast=fast)
    assert t.find_average_of("price") == 2.0
    assert t.get_row(1) == {"price": 1.5, "n": 1}


def test_get_cell_at_row_by_name_is_never_read_as_the_column():
    r = sdata.table({"term": ["x"], "p-value": [0.5]})
    with pytest.raises(SimplydataError):
        r.get_cell_at(row="p-value")
    assert r.get_cell_at("p-value") == 0.5


def test_endless_iterators_stop_instead_of_filling_the_memory():
    for endless in (itertools.count(), itertools.cycle([1, 2]), itertools.repeat(1)):
        with pytest.raises(ValueError) as caught:
            sdata.number_list(endless)
        assert isinstance(caught.value, SimplydataError)
    assert list(sdata.number_list(itertools.repeat(1, 3))) == [1, 1, 1]


def test_numbers_shape_and_grid_shape_with_a_value():
    assert sdata.number_list([1, 2, 3]).shape == (3,)
    with pytest.raises(TypeError) as caught:
        sdata.number_grid([[1, 2], [3, 4]]).shape(5)
    assert isinstance(caught.value, SimplydataError)


def test_other_words_given_a_table_stop_kindly():
    calls = [lambda: sdata.chart(three()).use_shapes(three()),
             lambda: sdata.number_list([1, 2, 3]).find_bin_of_each("marks", three()),
             lambda: sdata.number_grid([[1, 2], [3, 4]]).smooth("marks", three()),
             lambda: three().count_empty_cells_in([three()])]
    for call in calls:
        with pytest.raises(SimplydataError):
            call()


def test_table_equality_prints_nothing_and_is_the_check_if_same_as_answer(capsys):
    t, same, fewer = three(), three(), three().keep_first_rows(2)
    capsys.readouterr()
    assert (t == same) is True and (t == fewer) is False
    assert capsys.readouterr().out == ""
