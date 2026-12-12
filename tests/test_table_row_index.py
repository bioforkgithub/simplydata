"""A pandas table with its own row index: simplydata tables keep no row index (G12, approved), so every word works
on the rows in the order they stand, whatever the index holds (unsorted numbers, text, repeats, two levels, dates).

Each word is run on a table whose index is shuffled and on the same table with the plain index 0, 1, 2 ...; the
answers must be the same, row by row, on both engines (fast=True runs Polars underneath)."""

from __future__ import annotations

import contextlib
import io

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata

ENGINES = [False, True]  # pandas, then Polars (fast=True)

INDEXES = {
    "unsorted numbers": lambda n: pd.Index([5, 3, 0, 4, 1, 2]),
    "reversed numbers": lambda n: pd.Index([5, 4, 3, 2, 1, 0]),
    "text": lambda n: pd.Index(["f", "b", "e", "a", "d", "c"]),
    "repeated labels": lambda n: pd.Index([1, 1, 0, 0, 2, 2]),
    "two levels": lambda n: pd.MultiIndex.from_tuples([("b", 2), ("a", 1), ("b", 1), ("a", 2), ("c", 1), ("c", 0)]),
    "dates": lambda n: pd.DatetimeIndex(["2024-01-06", "2024-01-02", "2024-01-05", "2024-01-01", "2024-01-04",
                                         "2024-01-03"]),
    "named": lambda n: pd.Index([10, 30, 20, 50, 40, 0], name="sample"),
}


def _frame(fast):
    """One column of each kind; a pandas table also gets a column of mixed values (Polars has no such column)."""
    data = {
        "flag": pd.Series([True, None, False, True, False, None], dtype=object),  # True, False and empty: objects
        "yes": [True, False, True, True, False, False],
        "maybe": pd.array([True, None, False, False, True, None], dtype="boolean"),
        "group": pd.Categorical(["b", "a", "b", "a", "c", "c"]),
        "name": ["ann", None, "cy", "dee", "eve", "fay"],
        "day": pd.to_datetime(["2024-03-01", None, "2024-01-15", "2024-02-10", "2024-05-05", "2024-04-01"]),
        "sales": [10, 20, 30, 40, 50, 60],
        "score": [1.5, np.nan, 3.5, 2.0, 0.5, 4.0],
        "code": ["1", "x", "3", None, "5", "6"],
    }
    if not fast:
        data["mixed"] = pd.Series([1, "a", None, 2.5, "b", True], dtype=object)
    return pd.DataFrame(data)


def _plain(result):
    """Any answer as plain values to compare: a table (or pandas table) as positional rows, numbers as a list."""
    if getattr(result, "_is_simplydata_table", False):
        result = result.as_pandas()
    if isinstance(result, pd.DataFrame):
        return result.reset_index(drop=True)
    if hasattr(result, "as_numpy"):
        return result.as_numpy().tolist()
    if isinstance(result, np.ndarray):
        return result.tolist()
    return result


WORDS = {
    "no step": lambda t: t,
    "as_pandas": lambda t: t.as_pandas(),
    "as_polars": lambda t: t.remove_columns("mixed").as_polars().to_pandas()
    if "mixed" in t.get_column_names() else t.as_polars().to_pandas(),  # Polars holds no column of mixed values
    "get_column flag": lambda t: t.get_column("flag"),
    "get_column sales": lambda t: t.get_column("sales"),
    "get_row": lambda t: [t.get_row(i) for i in range(0, 6)],
    "number_grid": lambda t: sdata.number_grid(t.keep_columns("flag", "yes", "sales", "score")),
    "keep_rows_where": lambda t: t.keep_rows_where("sales", is_above=15),
    "keep_rows_where flag": lambda t: t.keep_rows_where("flag", is_equal_to=True),
    "keep_rows_by_position": lambda t: t.keep_rows_by_position([1, 3, 4]),
    "keep_first_rows": lambda t: t.keep_first_rows(4),
    "sort_by": lambda t: t.sort_by("score"),
    "sort_by flag": lambda t: t.sort_by("flag", "sales"),
    "remove_rows_with_empty_cells_in": lambda t: t.remove_rows_with_empty_cells_in(),
    "remove_duplicate_rows": lambda t: t.remove_duplicate_rows(columns=["group"]),
    "fill_empty_cells_in flag": lambda t: t.fill_empty_cells_in("flag", with_value=False),
    "fill_empty_cells_in maybe": lambda t: t.fill_empty_cells_in("maybe", with_value=True),
    "fill_empty_cells_in name": lambda t: t.fill_empty_cells_in("name", with_value="zed"),
    "fill_empty_cells_in average": lambda t: t.fill_empty_cells_in("score", with_the="average"),
    "fill_empty_cells_in value above": lambda t: t.fill_empty_cells_in("flag", with_the="value above"),
    "fill_empty_cells_in line": lambda t: t.fill_empty_cells_in("score", with_the="line between neighbours"),
    "replace_values_in flag": lambda t: t.replace_values_in("flag", True, with_value=False),
    "replace_values_in name": lambda t: t.replace_values_in("name", "ann", with_value="anna"),
    "turn_into_text flag": lambda t: t.turn_into_text("flag"),
    "turn_into_numbers code": lambda t: t.turn_into_numbers("code"),
    "turn_into_numbers flag": lambda t: t.turn_into_numbers("flag"),
    "turn_into_dates": lambda t: t.turn_into_text("day").turn_into_dates("day"),
    "turn_into_uppercase": lambda t: t.turn_into_uppercase("name"),
    "turn_into_categories": lambda t: t.turn_into_categories("name", in_order=["fay", "eve", "dee", "cy", "ann"]),
    "add_column formula": lambda t: t.add_column("double", "sales * 2"),
    "add_column if": lambda t: t.add_column("chosen", "sales if flag else score"),
    "add_column if function": lambda t: t.add_column("chosen", "sqrt(sales) if flag else score"),
    "add_column summary per group": lambda t: t.add_column("share", "sales / total(sales)", for_each_group_in="group"),
    "add_column value": lambda t: t.add_column("one", value=1),
    "add_column from_column": lambda t: t.add_column("more", from_column="sales", plus=1),
    "add_column by_running": lambda t: t.add_column("both", by_running=lambda row: f"{row['flag']}-{row['sales']}"),
    "add_rank_column": lambda t: t.add_rank_column("place", from_column="score", for_each_group_in="group"),
    "add_running_column": lambda t: t.add_running_column("so_far", from_column="sales", for_each_group_in="group"),
    "add_rolling_column": lambda t: t.add_rolling_column("rolling", from_column="score", window=2, show="median"),
    "add_row_summary_column": lambda t: t.add_row_summary_column("both", columns=["sales", "score"]),
    "rename_columns": lambda t: t.rename_columns({"flag": "ok"}),
    "move_columns": lambda t: t.move_columns("flag", to="end"),
    "remove_columns": lambda t: t.remove_columns("sales"),
    "count_rows per group": lambda t: t.count_rows(for_each_group_in="flag"),
    "find_average_of per group": lambda t: t.find_average_of("sales", for_each_group_in="flag"),
    "count_different_values_in": lambda t: t.count_different_values_in("name", for_each_group_in="group"),
    "gather_into_rows": lambda t: t.keep_columns("name", "sales", "score").gather_into_rows(["sales", "score"]),
    "join_with": lambda t: t.join_with(sdata.table(pd.DataFrame({"name": ["cy", "ann"], "extra": [1, 2]})),
                                       using="name", keep="all rows from this table"),
    "undo": lambda t: t.sort_by("score").undo(),
    "start_again": lambda t: t.sort_by("score").start_again(),
    "make_copy": lambda t: t.make_copy(),
}


def _run(word, frame, fast):
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            return _plain(WORDS[word](sdata.table(frame, fast=fast)))
        except sdata.SimplydataError as error:  # a refusal must be the same refusal on both tables
            return f"SimplydataError: {error}"


def _same(one, other):
    if isinstance(one, pd.DataFrame):
        pd.testing.assert_frame_equal(one, other, check_exact=True)
    else:
        assert repr(one) == repr(other)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word", list(WORDS))
def test_a_table_with_its_own_row_index_gives_the_same_answer_row_by_row(word, fast):
    plain = _frame(fast)
    expected = _run(word, plain, fast)
    assert not (isinstance(expected, str) and expected.startswith("SimplydataError")), expected
    for name, index in INDEXES.items():
        shuffled = plain.set_axis(index(len(plain)), axis=0)
        found = _run(word, shuffled, fast)
        try:
            _same(found, expected)
        except AssertionError as problem:
            raise AssertionError(f"{word}, index {name}: {problem}") from None


@pytest.mark.parametrize("fast", ENGINES)
def test_the_reported_case_keeps_the_rows_of_each_column_together(fast):
    """index 2, 1, 0 with flag True, empty, False and sales 10, 20, 30: each row stays whole."""
    df = pd.DataFrame({"flag": pd.Series([True, None, False], dtype=object).to_numpy(), "sales": [10, 20, 30]},
                      index=[2, 1, 0])
    table = sdata.table(df, fast=fast)
    rows = [table.get_row(i) for i in (0, 1, 2)]
    assert [(r["flag"], r["sales"]) for r in rows] == [(True, 10), (None, 20), (False, 30)]
    back = table.as_pandas()
    assert back["flag"].tolist() == [True, None, False] and back["sales"].tolist() == [10, 20, 30]


@pytest.mark.parametrize("fast", ENGINES)
def test_a_table_keeps_no_row_index_from_its_first_step(fast):
    """The user's index is dropped as the table is made (as after every step), not kept as a column; the user's
    own pandas table keeps its index."""
    df = pd.DataFrame({"flag": pd.Series([True, None, False], dtype=object), "sales": [10, 20, 30]})
    df.index = pd.Index([2, 1, 0], name="sample")
    table = sdata.table(df, fast=fast)
    back = table.as_pandas()
    assert isinstance(back.index, pd.RangeIndex) and back.index.tolist() == [0, 1, 2]
    assert back.columns.tolist() == ["flag", "sales"]
    assert back.index.name is None
    assert df.index.tolist() == [2, 1, 0] and df.index.name == "sample"
    assert table.sort_by("sales", biggest_first=True).start_again().as_pandas().index.tolist() == [0, 1, 2]
