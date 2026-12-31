"""Tied rows are ordered by the parent package itself (owner's decision, 2026-12-01, option C).

sort_by: pandas sort_values(kind="stable", na_position="last") on the normal engine, Polars
sort(maintain_order=True, nulls_last=True) on the fast one; no row-number tiebreak of ours.
count_each: the order of pandas value_counts() (biggest count first, ties in first-seen order) on both
engines; the fast engine stays Polars (no pandas step in between).
"""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata.table import table as make_table

pl = pytest.importorskip("polars")

TIES = pd.DataFrame({
    "k": ["b", "a", "b", None, "a", "b", None, "a", "b"],
    "n": [2.0, 1.0, 2.0, np.nan, 1.0, 3.0, np.nan, np.nan, 2.0],
    "id": list(range(9)),
})

SORTS = [
    (["k"], [False]), (["k"], [True]), (["n"], [False]), (["n"], [True]),
    (["k", "n"], [False, False]), (["k", "n"], [True, True]), (["k", "n"], [False, True]),
    (["n", "k"], [True, False]),
]


def pandas_order(columns, directions):
    return TIES.sort_values(columns, ascending=[not d for d in directions], kind="stable",
                            na_position="last")["id"].tolist()


def polars_order(columns, directions):
    return pl.from_pandas(TIES).sort(columns, descending=directions, nulls_last=True,
                                     maintain_order=True)["id"].to_list()


def ids(table):
    native = table._frame.to_native()
    return native["id"].to_list() if isinstance(native, pl.DataFrame) else native["id"].tolist()


@pytest.mark.parametrize("columns, directions", SORTS)
def test_sort_by_ties_are_the_parent_stable_sort(columns, directions):
    normal = make_table(TIES).sort_by(*columns, biggest_first=directions)
    fast = make_table(TIES, fast=True).sort_by(*columns, biggest_first=directions)
    assert ids(normal) == pandas_order(columns, directions)
    assert ids(fast) == polars_order(columns, directions)
    assert ids(normal) == ids(fast)


def test_sort_by_calls_pandas_stable_sort(monkeypatch):
    seen = []
    original = pd.DataFrame.sort_values

    def record(self, *args, **kwargs):
        seen.append(kwargs)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(pd.DataFrame, "sort_values", record)
    make_table(TIES).sort_by("k", "n", biggest_first=[False, True])
    assert seen and seen[-1].get("kind") == "stable" and seen[-1].get("na_position") == "last"
    assert seen[-1].get("ascending") == [True, False]


def test_sort_by_calls_polars_maintain_order_and_stays_polars(monkeypatch):
    seen = []
    original = pl.DataFrame.sort

    def record(self, *args, **kwargs):
        seen.append(kwargs)
        return original(self, *args, **kwargs)

    def no_pandas(*args, **kwargs):
        raise AssertionError("the fast engine went through pandas")

    t = make_table(TIES, fast=True)
    monkeypatch.setattr(pl.DataFrame, "sort", record)
    monkeypatch.setattr(pl.DataFrame, "to_pandas", no_pandas)
    t.sort_by("k", "n", biggest_first=[False, True])
    assert seen and seen[-1].get("maintain_order") is True and seen[-1].get("nulls_last") is True
    assert seen[-1].get("descending") == [False, True]
    assert isinstance(t._frame.to_native(), pl.DataFrame)


def test_sort_by_adds_no_row_number_column(monkeypatch):
    import narwhals as nw

    def no_index(*args, **kwargs):
        raise AssertionError("sort_by added a row-number column of its own")

    for fast in (False, True):
        t = make_table(TIES, fast=fast)
        monkeypatch.setattr(nw.DataFrame, "with_row_index", no_index)
        t.sort_by("k", biggest_first=True)
        monkeypatch.undo()


def counted(table, column):
    native = table._frame.to_native()
    if isinstance(native, pl.DataFrame):
        return native[column].to_list(), native["count"].to_list()
    return native[column].tolist(), native["count"].tolist()


def same_values(got, expected):
    assert len(got) == len(expected)
    for g, e in zip(got, expected):
        assert (pd.isna(g) and pd.isna(e)) or g == e


@pytest.mark.parametrize("fast", [False, True])
def test_count_each_ties_follow_pandas_value_counts(fast):
    marks = sdata.get_example("marks")._frame.to_pandas()
    expected = marks["subject"].value_counts(dropna=False)
    assert expected.index.tolist() == ["Maths", "Science", "English"]  # all 18: first-seen order
    got = make_table(marks, fast=fast).count_each("subject")
    values, counts = counted(got, "subject")
    assert values == expected.index.tolist() and counts == expected.tolist()


@pytest.mark.parametrize("fast", [False, True])
def test_count_each_ties_with_empty_cells_follow_pandas_value_counts(fast):
    data = pd.DataFrame({"k": ["b", None, "c", "a", "b", None, "a", "c", "d"]})
    expected = data["k"].value_counts(dropna=False)
    got = make_table(data, fast=fast).count_each("k", in_percent=True)  # owner, 2026-12-02, rank 11
    values, counts = counted(got, "k")
    same_values(values, expected.index.tolist())
    assert counts == expected.tolist()
    native = got._frame.to_native()
    percent = native["percent"].to_list() if fast else native["percent"].tolist()
    assert percent == [22.2, 22.2, 22.2, 22.2, 11.1]


@pytest.mark.parametrize("fast", [False, True])
def test_count_each_combinations_ties_follow_pandas_value_counts(fast):
    data = pd.DataFrame({"a": ["y", "x", "y", "x", None, None, "z"], "b": [2, 1, 2, 1, 3, 3, 4]})
    expected = data.value_counts(["a", "b"], dropna=False)
    got = make_table(data, fast=fast).count_each(["a", "b"])
    native = got._frame.to_native()
    rows = [tuple(r) for r in native.select(["a", "b"]).rows()] if fast else \
        list(native[["a", "b"]].itertuples(index=False, name=None))
    same_values([r[0] for r in rows], [i[0] for i in expected.index])
    assert [r[1] for r in rows] == [i[1] for i in expected.index]


def test_count_each_in_many_groups_orders_ties_as_its_own_engine():
    draw = np.random.default_rng(0)
    data = pd.DataFrame({"g": draw.integers(0, 200, 400), "v": draw.choice([f"p{i:02d}" for i in range(40)], 400)})
    normal, fast = (make_table(data, fast=f).count_each("v", for_each_group_in="g").as_pandas() for f in (False, True))
    parent = data.groupby("g")["v"].value_counts().reset_index()
    assert normal.values.tolist() == parent.values.tolist()  # pandas, whatever its order inside a tie
    first = data.drop_duplicates().reset_index().merge(parent, on=["g", "v"])
    first = first.sort_values(["g", "count", "index"], ascending=[True, False, True])[["g", "v", "count"]]
    assert fast.values.tolist() == first.values.tolist()  # Polars: equal counts in the order they first appear


def test_count_each_fast_engine_stays_polars(monkeypatch):
    def no_pandas(*args, **kwargs):
        raise AssertionError("the fast engine went through pandas")

    t = make_table(TIES, fast=True)
    monkeypatch.setattr(pl.DataFrame, "to_pandas", no_pandas)
    one = t.count_each("k")
    two = t.count_each(["k", "n"])
    assert isinstance(one._frame.to_native(), pl.DataFrame)
    assert isinstance(two._frame.to_native(), pl.DataFrame)


# ---------------------------------------------------------------- other words that sort rows
def calls_of(monkeypatch, fast):
    """Record the keywords of every native sort: pandas sort_values or Polars sort."""
    seen = []
    cls, name = (pl.DataFrame, "sort") if fast else (pd.DataFrame, "sort_values")
    original = getattr(cls, name)

    def record(self, *args, **kwargs):
        seen.append(kwargs)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(cls, name, record)
    return seen


def stable(seen, fast):
    return bool(seen) and all(s.get("maintain_order") is True if fast else s.get("kind") == "stable" for s in seen)


@pytest.mark.parametrize("fast", [False, True])
def test_add_row_number_column_sorted_by_uses_the_parent_stable_sort(monkeypatch, fast):
    t = make_table(TIES, fast=fast)
    seen = calls_of(monkeypatch, fast)
    t.add_row_number_column("rn", sorted_by="n")
    assert stable(seen[:1], fast)  # the sort by "n"; the later sort by the (unique) row number puts the rows back
    monkeypatch.undo()
    order = TIES.sort_values("n", kind="stable", na_position="last")
    expected = pd.Series(range(0, len(TIES)), index=order.index).sort_index().tolist()
    native = t._frame.to_native()
    assert (native["rn"].to_list() if fast else native["rn"].tolist()) == expected


@pytest.mark.parametrize("fast", [False, True])
def test_add_missing_combinations_uses_the_parent_stable_sort(monkeypatch, fast):
    data = pd.DataFrame({"k": ["b", "a", "b", "a"], "j": ["x", "x", "x", "y"], "id": [0, 1, 2, 3]})
    t = make_table(data, fast=fast)
    seen = calls_of(monkeypatch, fast)
    t.add_missing_combinations_of("k", "j")
    assert stable(seen, fast)
    monkeypatch.undo()
    assert ids(t)[:4] == [1, 3, 0, 2]  # the tied b / x rows keep their order


@pytest.mark.parametrize("fast", [False, True])
def test_check_random_order_sorted_by_uses_the_parent_stable_sort(monkeypatch, fast):
    data = pd.DataFrame({"x": [5.0, 1.0, 4.0, 2.0, 6.0, 3.0, 7.0, 0.5], "day": [1, 1, 2, 2, 3, 3, 4, 4]})
    t = make_table(data, fast=fast)
    seen = calls_of(monkeypatch, fast)
    t.check_random_order("x", sorted_by="day")
    assert stable(seen, fast)


def test_numbers_count_each_ties_follow_pandas_value_counts():
    values = [3.0, 1.0, 3.0, np.nan, 1.0, np.nan, 2.0]
    expected = pd.Series(values).value_counts(dropna=False)
    got = sdata.number_list(values).count_each()._frame.to_native()
    same_values(got["number"].tolist(), expected.index.tolist())
    assert got["count"].tolist() == expected.tolist() == [2, 2, 2, 1]
