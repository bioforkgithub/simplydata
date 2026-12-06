"""Python merge, batch PY1 (Manish, 2026-12-01: "If you know Python, you know simplydata").

simplydata's objects behave like Python's own built-in types and its standard library, with simplydata's words:
1. every friendly stop is also the built-in exception a Python programmer would catch (KeyError for a missing
   column, FileNotFoundError for a missing file, IndexError for a position that is not there, ValueError for a
   value that does not fit, TypeError for the wrong kind of value, AttributeError for table.x = 5), and
   `except SimplydataError` still catches all of them;
2. tables, numbers, grids, formulas and distributions work with Python's containers and tools: "col" in table,
   for row in table, list(), dict(), reversed(), any iterable where a list is taken, pathlib paths, Decimal,
   ==, hash, pickle and copy, format specs, dir(sdata);
3. get_cell_at reads the only row of a one-row table (a result) without row=;
4. fit_formula's nonlinear fits use trust region by default (NIST StRD: 52 of 54 fits to 6 digits or more,
   against 36 of 54 for Levenberg-Marquardt);
5. grid.shape and block.shape give the size like NumPy (a tuple), and can still be called.
Each test here failed before the batch (on ecb5e52) and passes after.
"""

from __future__ import annotations

import copy
import csv
import datetime as dt
import decimal
import io
import os
import pathlib
import pickle
import types

import numpy as np
import pytest

import simplydata as sdata
from simplydata._errors import _NOTED, SimplydataError

MARKS_CSV = os.path.join(os.path.dirname(sdata.__file__), "data", "marks.csv")


def marks():
    return sdata.get_example("marks")


def fast_marks():
    return sdata.table(MARKS_CSV, fast=True)


def _chart():
    return sdata.chart(sdata.get_example("marks"))


# ---------------------------------------------------------------- 1. errors are also Python's built-in exceptions
# Every row of the audit's exception table (python-merge/summary.txt, section 3), with the built-in a Python
# programmer would write in `except`.
EXCEPTIONS = [
    ("missing column (keep_rows_where)", lambda d: marks().keep_rows_where("markz", is_above=5), KeyError),
    ("missing column (get_column)", lambda d: marks().get_column("markz"), KeyError),
    ("missing column (find_average_of)", lambda d: marks().find_average_of("markz"), KeyError),
    ("missing column (sort_by)", lambda d: marks().sort_by("markz"), KeyError),
    ("missing column, fast engine", lambda d: fast_marks().get_column("markz"), KeyError),
    ("missing column (join_with)", lambda d: marks().join_with(marks(), using="nope"), KeyError),
    ("missing column (rename_column)", lambda d: marks().rename_column("nope", to="x"), KeyError),
    ("missing column (compare_averages_of)",
     lambda d: marks().compare_averages_of("marks", for_each_group_in="nope"), KeyError),
    ("missing column (chart)", lambda d: _chart().draw_bars(x="nope", y="marks"), KeyError),
    ("missing example", lambda d: sdata.get_example("nope"), KeyError),
    ("missing file (table, text)", lambda d: sdata.table(os.path.join(d, "nope.csv")), FileNotFoundError),
    ("missing file (table, Path)", lambda d: sdata.table(pathlib.Path(d) / "nope.csv"), FileNotFoundError),
    ("missing file (number_list)", lambda d: sdata.number_list(os.path.join(d, "nope.txt")), FileNotFoundError),
    ("missing file (chart)", lambda d: sdata.chart(os.path.join(d, "nope.csv")), FileNotFoundError),
    ("missing file (number_list .wav)", lambda d: sdata.number_list(os.path.join(d, "nope.wav")), FileNotFoundError),
    ("missing file (number_block .nc)", lambda d: sdata.number_block(os.path.join(d, "nope.nc")), FileNotFoundError),
    ("save into a missing folder (table)", lambda d: marks().save(os.path.join(d, "no", "t.csv")), FileNotFoundError),
    ("save into a missing folder (chart)",
     lambda d: _chart().draw_dots(x="hours", y="marks").save(os.path.join(d, "no", "c.png")), FileNotFoundError),
    ("row out of range (get_row(999))", lambda d: marks().get_row(998), IndexError),
    ("row -55 (get_row(-55))", lambda d: marks().get_row(-55), IndexError),
    ("cell out of range (get_cell_at(row=999))", lambda d: marks().get_cell_at(row=998, column="marks"), IndexError),
    ("position out of range (numbers.get_number_at(98))",
     lambda d: sdata.number_list([1, 2]).get_number_at(98), IndexError),
    ("position -3 (numbers.get_number_at(-3))", lambda d: sdata.number_list([1, 2]).get_number_at(-3), IndexError),
    ("position out of range (grid.get_number_at(row=8))",
     lambda d: sdata.number_grid([[1, 2], [3, 4]]).get_number_at(row=8, column=0), IndexError),
    ("keep_rows_by_position(999)", lambda d: marks().keep_rows_by_position(998), IndexError),
    ("wrong value (keep_first_rows(-1))", lambda d: marks().keep_first_rows(-1), ValueError),
    ("bad distribution name", lambda d: sdata.distribution("normul"), ValueError),
    ("bad distribution parameter",
     lambda d: sdata.distribution("normal", average=0, standard_deviation=-1), ValueError),
    ("bad formula text", lambda d: sdata.formula("x +* 2"), ValueError),
    ("text in number_list", lambda d: sdata.number_list(["a", "b"]), ValueError),
    ("ragged grid", lambda d: sdata.number_grid([[1, 2], [3]]), ValueError),
    ("lengths that do not line up (numbers + numbers)",
     lambda d: sdata.number_list([1, 2]) + sdata.number_list([1, 2, 3]), ValueError),
    ("lengths that do not line up (table from a dict)", lambda d: sdata.table({"a": [1, 2], "b": [1]}), ValueError),
    ("unknown file type (save)", lambda d: marks().save(os.path.join(d, "t.weird")), ValueError),
    ("unknown file type (number_block)", lambda d: sdata.number_block(os.path.join(d, "nope.weird")), ValueError),
    ("missing .npy file (number_block)", lambda d: sdata.number_block(os.path.join(d, "nope.npy")), FileNotFoundError),
    ("column name already there", lambda d: marks().rename_column("name", to="marks"), ValueError),
    ("bool() of several yes/no values", lambda d: bool(sdata.number_list([1, 2]) > 1), ValueError),
    ("wrong kind (is_above='abc')", lambda d: marks().keep_rows_where("marks", is_above="abc"), TypeError),
    ("wrong kind (keep_first_rows('a'))", lambda d: marks().keep_first_rows("a"), TypeError),
    ("wrong kind (table(42))", lambda d: sdata.table(42), TypeError),
    ("wrong kind (number_list(None))", lambda d: sdata.number_list(None), TypeError),
    ("wrong kind (numbers.add('x'))", lambda d: sdata.number_list([1, 2]).add("x"), TypeError),
    ("wrong kind (average of a text column)", lambda d: marks().find_average_of("name"), TypeError),
    ("unknown option", lambda d: marks().keep_rows_where("marks", is_abuv=5), TypeError),
    ("missing first argument", lambda d: marks().keep_rows_where(), TypeError),
    ("numbers[2]", lambda d: sdata.number_list([1, 2])[2], IndexError),
    ("grid[2]", lambda d: sdata.number_grid([[1, 2], [3, 4]])[2], IndexError),
    ("block[0]", lambda d: sdata.number_block(np.zeros((2, 2, 2)))[0], TypeError),
    ("table[0]", lambda d: marks()[0], TypeError),
    ("table.x = 5", lambda d: setattr(marks(), "marks", 5), AttributeError),
    ("numbers.x = 5", lambda d: setattr(sdata.number_list([1, 2]), "x", 5), AttributeError),
    ("distribution.x = 5", lambda d: setattr(sdata.distribution("normal"), "x", 5), AttributeError),
    ("formula.x = 5", lambda d: setattr(sdata.formula("x + 1"), "x", 5), AttributeError),
    ("chart.x = 5", lambda d: setattr(_chart(), "x", 5), AttributeError),
]


@pytest.mark.parametrize("label, call, builtin", EXCEPTIONS, ids=[row[0] for row in EXCEPTIONS])
def test_each_stop_is_also_the_built_in_a_programmer_would_catch(label, call, builtin, tmp_path):
    with pytest.raises(builtin) as caught:
        call(str(tmp_path))
    assert isinstance(caught.value, SimplydataError), label  # `except SimplydataError` keeps working


def test_a_missing_column_reads_normally_although_it_is_a_key_error():
    with pytest.raises(KeyError) as caught:
        marks().get_column("markz")
    said = str(caught.value)
    assert said.startswith('Column "markz" not found.'), said  # KeyError's str() would put it in quotes
    assert "Did you mean \"marks\"?" in said


def test_the_built_in_catches_it_in_plain_python(tmp_path):
    try:
        marks().get_column("markz")
    except KeyError:
        missing = True
    assert missing
    try:
        sdata.table(str(tmp_path / "nope.csv"))
    except FileNotFoundError as error:
        assert "not found" in str(error)


def test_numbers_grid_and_table_brackets_stop_with_the_same_kind():
    from simplydata.table._base import PickingError

    # numbers[0] and grid[0] stopped here until 2026-12-01; positions now count from 0 (owner's decision), so they
    # index like a Python list / NumPy array; a block and a table still stop
    numbers = sdata.number_list([1, 2])
    assert numbers[0] == list(numbers)[0] == 1 and numbers[-1] == list(numbers)[-1] == 2
    grid = sdata.number_grid([[1, 2], [3, 4]])
    assert list(grid[0]) == [1, 2] and grid[1, 0] == 3
    for thing in (sdata.number_block(np.zeros((2, 2, 2))), marks()):
        with pytest.raises(PickingError):
            thing[0]


# ---------------------------------------------------------------- 2. Python's containers and types
@pytest.mark.parametrize("make", [marks, fast_marks], ids=["pandas", "fast"])
def test_in_asks_about_column_names_as_dict_keys(make):
    table = make()
    assert "marks" in table and "name" in table
    assert "markz" not in table
    assert "Asha" not in table  # a value is not a column name (as a dict's values)
    assert 5 not in table


def _every_row(table):
    return [table.get_row(i) for i in range(len(table))]


@pytest.mark.parametrize("name", ["marks", "weather", "trial", "clinic", "rain", "fjord_logger", "sensor"])
def test_a_loop_gives_each_row_as_get_row_gives_it(name, capsys):
    table = sdata.get_example(name)
    rows = [row for row in table]
    assert rows == _every_row(table)
    assert list(table) == rows
    assert list(reversed(table)) == rows[::-1]
    assert table.get_column_names() == sdata.get_example(name).get_column_names()  # the loop changes nothing


def test_a_loop_works_the_same_on_the_fast_engine():
    table = fast_marks()
    assert list(table) == _every_row(table)
    assert [row["marks"] for row in table] == [row["marks"] for row in marks()]


@pytest.mark.parametrize("make", [marks, fast_marks], ids=["pandas", "fast"])
def test_dict_of_a_table_refuses_to_guess_and_shows_both_readings(make):
    table = make()
    with pytest.raises(TypeError, match="could mean the columns or the rows") as caught:
        dict(table)
    assert "table.as_list()" in str(caught.value) and "table.get_column_names()" in str(caught.value)
    with pytest.raises(TypeError, match="could mean the columns or the rows"):
        {}.update(table)
    columns = {name: list(table.get_column(name)) for name in table.get_column_names()}  # as the stop shows
    assert list(columns) == table.get_column_names()
    assert columns["marks"] == [row["marks"] for row in _every_row(table)]
    assert table.as_list() == _every_row(table)


def test_unpacking_a_table_still_says_how_to_take_its_columns():
    from simplydata.table._base import PickingError

    with pytest.raises(PickingError) as caught:
        first, second = sdata.get_example("marks").keep_first_rows(2)
    assert "a, b = ... does not split it" in str(caught.value)


def test_a_loop_over_a_big_table_says_once_that_words_are_faster(capsys):
    _NOTED.discard("loop over a big table")
    big = sdata.table({"x": np.arange(100_001)})
    small = sdata.get_example("marks")
    capsys.readouterr()
    for _ in small:
        pass
    assert "Note: a loop" not in capsys.readouterr().out
    assert sum(1 for _ in big) == 100_001
    said = capsys.readouterr().out
    assert said.count("Note: a loop goes through the 100,001 rows one at a time") == 1
    for _ in big:
        pass
    assert "Note: a loop" not in capsys.readouterr().out  # once a session


@pytest.mark.parametrize("values, expected", [
    ((i * i for i in range(4)), [0, 1, 4, 9]),
    (map(int, ["1", "2", "3"]), [1, 2, 3]),
    ({3, 1, 2}, sorted({3, 1, 2})),
    ({"a": 1, "b": 2}.values(), [1, 2]),
    ({1: "a", 2: "b"}.keys(), [1, 2]),
    (frozenset([5]), [5]),
], ids=["generator", "map", "set", "dict values", "dict keys", "frozenset"])
def test_number_list_takes_any_iterable_as_list_does(values, expected):
    assert list(sdata.number_list(values)) == expected


def test_number_grid_takes_a_generator_of_rows():
    grid = sdata.number_grid(row for row in ([1, 2], [3, 4]))
    assert [list(r) for r in grid] == [[1, 2], [3, 4]]


def test_a_table_from_csv_dict_reader():
    table = sdata.table(csv.DictReader(io.StringIO("a,b\n1,2\n3,4\n")))
    assert table.get_column_names() == ["a", "b"] and len(table) == 2


def test_is_one_of_takes_a_range_and_a_set():
    by_list = len(marks().keep_rows_where("hours", is_one_of=[1, 2, 3, 4]))
    assert len(marks().keep_rows_where("hours", is_one_of=range(1, 5))) == by_list
    assert len(marks().keep_rows_where("hours", is_one_of={1, 2, 3, 4})) == by_list
    assert len(marks().keep_rows_where("hours", is_one_of=(h for h in [1, 2, 3, 4]))) == by_list


def test_keep_columns_takes_dict_keys():
    assert marks().keep_columns({"name": 1, "marks": 2}.keys()).get_column_names() == ["name", "marks"]


def test_every_reader_and_saver_takes_a_pathlib_path(tmp_path):
    folder = pathlib.Path(tmp_path)
    (folder / "x.txt").write_text("1\n2\n3\n")
    assert list(sdata.number_list(folder / "x.txt")) == [1, 2, 3]
    sdata.number_list([0.25, -0.5]).save(folder / "x.wav", time_step=1 / 8000)
    assert list(sdata.number_list(folder / "x.wav")) == pytest.approx([0.25, -0.5])
    sdata.number_list([1, 2]).save(folder / "n.csv")
    marks().save(folder / "t.csv")
    assert sdata.table(folder / "t.csv").check_if_same_as(sdata.table(str(folder / "t.csv")))
    sdata.number_grid([[1, 2], [3, 4]]).save(folder / "g.csv")
    _chart().draw_dots(x="hours", y="marks").save(folder / "c.png")
    assert sdata.chart(folder / "t.csv") is not None
    for name in ("x.wav", "n.csv", "t.csv", "g.csv", "c.png"):
        assert (folder / name).exists(), name


def test_decimal_is_a_number():
    assert list(sdata.number_list([decimal.Decimal("1.10"), decimal.Decimal("2.20")])) == [1.1, 2.2]
    above = len(marks().keep_rows_where("marks", is_above=70))
    assert len(marks().keep_rows_where("marks", is_above=decimal.Decimal("70"))) == above


def test_reversed_numbers_and_grid_as_a_list():
    numbers = sdata.number_list([1, 2, 3])
    assert list(reversed(numbers)) == [3, 2, 1]
    assert list(numbers) == [1, 2, 3]  # unchanged
    grid = sdata.number_grid([[1, 2], [3, 4]])
    assert [list(r) for r in reversed(grid)] == [[3, 4], [1, 2]]
    assert [list(r) for r in grid] == [[1, 2], [3, 4]]


@pytest.mark.parametrize("symbol", ["-", "*", "/", "**", "unary -"])
def test_table_arithmetic_stops_like_plus(symbol):
    table = marks()
    calls = {"-": lambda: table - 1, "*": lambda: table * 2, "/": lambda: table / 2, "**": lambda: table ** 2,
             "unary -": lambda: -table}
    with pytest.raises(TypeError) as caught:
        calls[symbol]()
    assert isinstance(caught.value, SimplydataError)
    assert str(caught.value).startswith("Tables are not ")
    assert "table.add_column(" in str(caught.value)


def test_minus_yes_no_values_is_a_plain_stop():
    with pytest.raises(TypeError) as caught:
        -(sdata.number_list([1, 2, 3]) > 1)
    assert isinstance(caught.value, SimplydataError)
    assert "== False" in str(caught.value)


def test_format_spec_on_numbers_stops_as_a_list_does():
    numbers = sdata.number_list([1.234, 5.678])
    with pytest.raises(TypeError) as caught:
        f"{numbers:.2f}"
    assert isinstance(caught.value, SimplydataError)
    assert '[f"{v:.2f}" for v in numbers]' in str(caught.value)
    assert [f"{v:.2f}" for v in numbers] == ["1.23", "5.68"]  # the way it shows works
    assert f"{numbers}" == str(numbers)  # no format: as print shows it


def test_a_huge_whole_number_gets_a_plain_message():
    with pytest.raises(ValueError) as caught:
        sdata.number_list([10 ** 30])
    assert isinstance(caught.value, SimplydataError)
    assert not isinstance(caught.value, OverflowError)
    assert "1e+30" in str(caught.value)


def test_dir_of_sdata_lists_words_not_modules():
    names = dir(sdata)
    modules = [n for n in names if isinstance(getattr(sdata, n), types.ModuleType)]
    assert modules == []
    assert all(word in names for word in sdata.__all__)  # tab completion still offers every word


@pytest.mark.parametrize("make", [
    lambda: sdata.distribution("normal", average=50, standard_deviation=10),
    lambda: sdata.distribution("binomial", tries=10, chance=0.3),
    lambda: sdata.distribution("poisson", average=4),
], ids=["normal", "binomial", "poisson"])
def test_a_distribution_pickles_and_deep_copies(make):
    dist = make()
    for again in (pickle.loads(pickle.dumps(dist)), copy.deepcopy(dist), copy.copy(dist)):
        assert type(again) is type(dist)
        assert again.show_parameters() == dist.show_parameters()
        assert again.find_percentile(90) == dist.find_percentile(90)


def test_python_dates_work_on_the_normal_engine_as_on_the_fast_one():
    days = [dt.date(2024, 1, 1), dt.date(2024, 3, 1), dt.date(2024, 5, 1)]
    for fast in (False, True):
        table = sdata.table({"day": days, "v": [1, 2, 3]}, fast=fast)
        assert len(table.make_copy().keep_rows_where("day", is_after=dt.date(2024, 2, 1))) == 2, fast
        assert len(table.make_copy().keep_rows_where("day", is_after="2024-02-01")) == 2, fast
        assert len(table.make_copy().keep_rows_where("day", is_before=dt.date(2024, 2, 1))) == 1, fast


def test_table_equality_is_check_if_same_as_and_tables_are_unhashable(capsys):
    table, same, other = marks(), marks(), marks().keep_first_rows(3)
    capsys.readouterr()
    assert (table == same) is True and (table != same) is False
    assert (table == other) is False and (table != other) is True
    assert capsys.readouterr().out == ""  # == gives the answer without check_if_same_as's sentence
    assert table in [same] and [other, same].index(table) == 1
    with pytest.raises(TypeError):
        hash(table)
    with pytest.raises(TypeError):
        {table}


def test_formulas_compare_equal_by_their_text_and_are_unhashable_as_they_change_in_place():
    first, second = sdata.formula("x + 1"), sdata.formula("x+1")
    assert first == second
    assert sdata.formula("x + 2") != first
    with pytest.raises(TypeError):  # equal by value and changed in place (make_simpler): unhashable, as a list
        hash(first)


# ---------------------------------------------------------------- 3. get_cell_at without row= on a one-row table
def test_get_cell_at_reads_the_only_row_of_a_result():
    result = marks().compare_averages_of("marks", for_each_group_in="class")
    assert len(result) == 1
    expected = result.get_cell_at(row=0, column="p-value")
    assert result.get_cell_at("p-value") == expected
    assert result.get_cell_at(column="p-value") == expected
    assert result.get_cell_at(0, "p-value") == expected  # the positional form keeps its meaning


def test_get_cell_at_still_needs_the_row_on_a_table_of_several_rows():
    with pytest.raises(SimplydataError) as caught:
        marks().get_cell_at(column="marks")
    assert "needs row=" in str(caught.value)
    assert marks().get_cell_at(2, "marks") == marks().get_cell_at(row=2, column="marks")


def test_get_cell_at_by_row_label_keeps_its_meaning():
    result = sdata.get_example("school").explain("marks", using=["hours"])
    assert result.get_cell_at("hours", "estimate") == result.get_cell_at(row=1, column="estimate")


# ---------------------------------------------------------------- 4. trust region is the default for fit_formula
def test_fit_formula_uses_trust_region_by_default_with_scipy_numbers(capsys):
    from scipy import optimize

    table = sdata.get_example("growth").keep_rows_where("country", is_equal_to="Applia")
    rows = table.as_pandas()
    capsys.readouterr()
    fit = table.fit_formula("population = a * exp(b * (year - 2000))")
    said = capsys.readouterr().out
    assert "Method: nonlinear least squares (trust region reflective), as R nls()" in said

    x, y = rows["year"].to_numpy(float), rows["population"].to_numpy(float)

    def leftover(p):
        return p[0] * np.exp(p[1] * (x - 2000)) - y

    scipy_fit = optimize.least_squares(leftover, [1.0, 1.0], method="trf", max_nfev=20000, xtol=1e-15, ftol=1e-15,
                                       gtol=1e-15, jac="3-point", diff_step=np.finfo(float).eps ** (1 / 3))
    assert fit.get_cell_at("a", "estimate") == pytest.approx(scipy_fit.x[0], rel=1e-9)
    assert fit.get_cell_at("b", "estimate") == pytest.approx(scipy_fit.x[1], rel=1e-9)


# ---------------------------------------------------------------- 5. grid.shape and block.shape as NumPy
def test_grid_shape_is_the_size_as_numpy_gives_it(capsys):
    grid = sdata.number_grid([[1, 2, 3], [4, 5, 6]])
    capsys.readouterr()
    assert grid.shape == (2, 3) and isinstance(grid.shape, tuple)
    assert grid.shape == np.asarray(grid).shape
    assert grid.shape() == (2, 3)  # still callable for older code
    assert "Note:" not in capsys.readouterr().out  # no old-name note: shape is not an old name any more


def test_block_shape_is_the_size_as_numpy_gives_it(capsys):
    block = sdata.number_block(of_shape=(2, 3, 4), filled_with=0)
    capsys.readouterr()
    assert block.shape == (2, 3, 4) and block.shape() == (2, 3, 4)
    assert capsys.readouterr().out == ""  # unlike find_shape, it prints nothing
