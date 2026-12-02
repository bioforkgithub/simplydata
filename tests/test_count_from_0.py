"""PY2 (owner's decision, 2026-12-01): every position counts from 0, as in Python.

"If you know Python, you know simplydata." Every word that takes a position takes 0 as the first and -1 as the last,
as a Python list, range(), pandas iloc and NumPy indexing do; every word that gives a position gives one that can be
used straight away in Python (list(numbers)[position] is the value the word reports). Brackets on numbers and grids
work as on a Python list and a NumPy array. Old calls written for counting from 1, such as get_row(1), now give the
SECOND row, and the tests below show it.
"""

import contextlib
import io

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata


def quiet(call, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args, **kwargs)


def said(call, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        call(*args, **kwargs)
    return out.getvalue()


@pytest.fixture
def marks():
    return sdata.get_example("marks")


@pytest.fixture
def frame():
    return sdata.get_example("marks").as_pandas()


VALUES = [5, 3, 9, 1, 7]
GRID = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]


def numbers():
    return sdata.number_list(*VALUES)


def grid():
    return sdata.number_grid(GRID)


def column(table, name):
    return list(table.get_column(name))


# ====================================================================== table words that take a position
def test_get_row_first_is_0_last_is_minus_1(marks, frame):
    assert marks.get_row(0) == frame.iloc[0].to_dict()
    assert marks.get_row(-1) == frame.iloc[-1].to_dict()
    assert marks.get_row(-1) == marks.get_row("last")
    assert marks.get_row(len(frame) - 1) == frame.iloc[len(frame) - 1].to_dict()


def test_get_row_1_is_now_the_second_row(marks, frame):
    assert marks.get_row(1) == frame.iloc[1].to_dict()
    assert marks.get_row(1) != frame.iloc[0].to_dict()


def test_get_row_past_the_end_is_an_index_error_that_says_count_from_0(marks):
    with pytest.raises(IndexError, match="count from 0"):
        marks.get_row(54)
    with pytest.raises(IndexError):
        marks.get_row(-55)


def test_get_cell_at_row_0_and_minus_1(marks, frame):
    assert marks.get_cell_at(row=0, column="marks") == frame["marks"].iloc[0]
    assert marks.get_cell_at(row=-1, column="marks") == frame["marks"].iloc[-1]
    assert marks.get_cell_at(row=1, column="name") == frame["name"].iloc[1]
    assert list(marks.get_cell_at(row=range(0, 3), column="marks")) == frame["marks"].iloc[0:3].tolist()
    assert list(marks.get_cell_at(row=[0, -1], column="marks")) == [frame["marks"].iloc[0], frame["marks"].iloc[-1]]


def test_keep_rows_by_position_counts_from_0_and_includes_both_ends(marks, frame):
    kept = quiet(marks.keep_rows_by_position, 0, to=2)
    assert column(kept, "marks") == frame["marks"].iloc[0:3].tolist()


def test_keep_rows_by_position_one_and_last(frame):
    first = quiet(sdata.get_example("marks").keep_rows_by_position, 0)
    assert column(first, "marks") == [frame["marks"].iloc[0]]
    last = quiet(sdata.get_example("marks").keep_rows_by_position, -1)
    assert column(last, "marks") == [frame["marks"].iloc[-1]]
    to_end = quiet(sdata.get_example("marks").keep_rows_by_position, -3, to=-1)
    assert column(to_end, "marks") == frame["marks"].iloc[-3:].tolist()


def test_keep_rows_by_position_list_and_step_and_range(frame):
    listed = quiet(sdata.get_example("marks").keep_rows_by_position, [0, 4, 8])
    assert column(listed, "marks") == frame["marks"].iloc[[0, 4, 8]].tolist()
    every = quiet(sdata.get_example("marks").keep_rows_by_position, 0, step=10)
    assert column(every, "marks") == frame["marks"].iloc[0::10].tolist()
    ranged = quiet(sdata.get_example("marks").keep_rows_by_position, range(0, 5))
    assert column(ranged, "marks") == frame["marks"].iloc[0:5].tolist()


def test_keep_rows_by_position_1_is_now_the_second_row(frame):
    kept = quiet(sdata.get_example("marks").keep_rows_by_position, 1)
    assert column(kept, "marks") == [frame["marks"].iloc[1]]


def test_keep_rows_by_position_for_each_group_counts_from_0(frame):
    kept = quiet(sdata.get_example("marks").keep_rows_by_position, [0], for_each_group_in="name")
    assert column(kept, "marks") == frame.groupby("name", sort=False).nth(0)["marks"].tolist()


def test_remove_rows_by_position_first_and_last(frame):
    gone = quiet(sdata.get_example("marks").remove_rows_by_position, 0)
    assert column(gone, "marks") == frame["marks"].iloc[1:].tolist()
    gone = quiet(sdata.get_example("marks").remove_rows_by_position, -1)
    assert column(gone, "marks") == frame["marks"].iloc[:-1].tolist()


def test_keep_and_remove_columns_by_position(marks, frame):
    kept = quiet(sdata.get_example("marks").keep_columns_by_position, 0, to=2)
    assert kept.get_column_names() == list(frame.columns[0:3])
    last = quiet(sdata.get_example("marks").keep_columns_by_position, -1)
    assert last.get_column_names() == [frame.columns[-1]]
    gone = quiet(sdata.get_example("marks").remove_columns_by_position, 0)
    assert gone.get_column_names() == list(frame.columns[1:])
    gone = quiet(sdata.get_example("marks").remove_columns_by_position, -1)
    assert gone.get_column_names() == list(frame.columns[:-1])


def test_text_characters_is_a_python_slice(frame):
    made = quiet(sdata.get_example("marks").add_column_with_part_of_text, "part", from_column="name",
                 characters=[0, 3])
    assert column(made, "part") == [n[0:3] for n in frame["name"]]
    made = quiet(sdata.get_example("marks").add_column_with_part_of_text, "part", from_column="name",
                 characters=[1, 4])
    assert column(made, "part") == [n[1:4] for n in frame["name"]]


# ====================================================================== numbers words that take a position
def test_numbers_get_number_at_first_0_last_minus_1():
    n = numbers()
    assert n.get_number_at(0) == VALUES[0]
    assert n.get_number_at(-1) == VALUES[-1]
    assert n.get_number_at(1) == VALUES[1]  # was the first number when positions counted from 1
    with pytest.raises(IndexError):
        n.get_number_at(len(VALUES))


def test_keep_and_remove_numbers_by_position():
    assert list(quiet(numbers().keep_numbers_by_position, 0)) == VALUES[0:1]
    assert list(quiet(numbers().keep_numbers_by_position, 1, to=3)) == VALUES[1:4]
    assert list(quiet(numbers().keep_numbers_by_position, -1)) == VALUES[-1:]
    assert list(quiet(numbers().keep_numbers_by_position, [0, -1])) == [VALUES[0], VALUES[-1]]
    assert list(quiet(numbers().remove_numbers_by_position, 0)) == VALUES[1:]
    assert list(quiet(numbers().remove_numbers_by_position, -1)) == VALUES[:-1]


# ====================================================================== brackets on numbers and grids
def test_numbers_brackets_are_python_list_brackets():
    n, plain = numbers(), list(VALUES)
    for i in range(-len(plain), len(plain)):
        assert n[i] == plain[i]
    assert list(n[1:3]) == plain[1:3]
    assert list(n[::2]) == plain[::2]
    assert list(n[-2:]) == plain[-2:]
    assert isinstance(n[0], int) and not isinstance(n[0], bool)
    with pytest.raises(IndexError):
        n[len(plain)]


def test_grid_brackets_are_numpy_brackets():
    g, a = grid(), np.array(GRID)
    assert g[0, 1] == a[0, 1]
    assert g[-1, -1] == a[-1, -1]
    assert list(g[0]) == a[0].tolist()
    assert list(g[-1]) == a[-1].tolist()
    assert list(g[:, 2]) == a[:, 2].tolist()
    assert g[0:2].as_numpy().tolist() == a[0:2].tolist()
    assert g[1:, :2].as_numpy().tolist() == a[1:, :2].tolist()
    with pytest.raises(IndexError):
        g[3, 0]


def test_brackets_give_a_copy():
    n = numbers()
    part = n[0:2]
    quiet(part.replace_each_number_that, 5, with_value=0)
    assert list(n) == VALUES


def test_table_brackets_stay_a_stop_that_says_count_from_0(marks):
    with pytest.raises(TypeError, match=r"get_row\(0\)") as stop:
        marks[0]
    assert "count from 0" in str(stop.value)


# ====================================================================== grid words that take a position
def test_grid_get_number_row_column():
    g, a = grid(), np.array(GRID)
    assert g.get_number_at(row=0, column=0) == a[0, 0]
    assert g.get_number_at(row=-1, column=-1) == a[-1, -1]
    assert g.get_number_at(row=1, column=2) == a[1, 2]
    assert list(g.get_row(0)) == a[0].tolist()
    assert list(g.get_row(-1)) == a[-1].tolist()
    assert list(g.get_column(0)) == a[:, 0].tolist()
    assert list(g.get_column(-1)) == a[:, -1].tolist()


def test_grid_keep_and_remove_rows_and_columns():
    a = np.array(GRID)
    assert quiet(grid().keep_rows_by_position, 0, to=1).as_numpy().tolist() == a[0:2].tolist()
    assert quiet(grid().keep_rows_by_position, -1).as_numpy().tolist() == a[-1:].tolist()
    assert quiet(grid().remove_rows_by_position, 0).as_numpy().tolist() == a[1:].tolist()
    assert quiet(grid().keep_columns_by_position, 0, to=1).as_numpy().tolist() == a[:, 0:2].tolist()
    assert quiet(grid().remove_columns_by_position, -1).as_numpy().tolist() == a[:, :-1].tolist()


def test_grid_pairs_and_each_row_at():
    a = np.array(GRID)
    assert list(quiet(grid().get_numbers_at_pairs, rows=[0, 2], columns=[1, -1])) == a[[0, 2], [1, -1]].tolist()
    found = quiet(grid().get_numbers_from_each_row_at, columns=[0, 1, 2])
    assert list(found) == np.take_along_axis(a, np.array([[0], [1], [2]]), axis=1).ravel().tolist()


def test_grid_add_rows_and_columns_before():
    a = np.array(GRID)
    made = quiet(grid().add_rows, [[9, 9, 9]], before_row=0)
    assert made.as_numpy().tolist() == np.insert(a, 0, [9, 9, 9], axis=0).tolist()
    made = quiet(grid().add_columns, [[9, 9, 9]], before_column=1)
    assert made.as_numpy().tolist() == np.insert(a, 1, 9, axis=1).tolist()


def test_grid_row_step_and_find_fact():
    a = np.array(GRID, dtype=float)
    swapped = quiet(grid().do_row_step, "swap", rows=[0, 1])
    assert swapped.as_numpy().tolist() == a[[1, 0, 2]].tolist()
    minor = quiet(grid().find_fact, "minor", row=0, column=0)
    assert minor == pytest.approx(np.linalg.det(a[1:, 1:]))


def test_grid_replace_numbers_at_positions_and_find_positions_where():
    a = np.array(GRID)
    positions = quiet(grid().find_positions_where, is_above=5)
    rows, columns = list(positions.get_column("row")), list(positions.get_column("column"))
    assert list(zip(rows, columns)) == [tuple(p) for p in np.argwhere(a > 5).tolist()]
    for r, c in zip(rows, columns):
        assert a[r, c] > 5  # usable straight away in Python and NumPy
    replaced = quiet(grid().replace_numbers_where, at_positions=positions, with_value=0)
    assert replaced.as_numpy().tolist() == np.where(a > 5, 0, a).tolist()


def test_grid_smooth_rank_counts_from_0_as_scipy():
    from scipy import ndimage

    a = np.array(GRID, dtype=float)
    smoothed = quiet(grid().smooth, test_method="rank", rank=0, window=3)
    assert smoothed.as_numpy().tolist() == ndimage.rank_filter(a, 0, size=3, mode="nearest").tolist()


# ====================================================================== block words that take a position
def block():
    return sdata.number_block(np.arange(24).reshape(2, 3, 4), directions_named=["hour", "row", "column"])


def test_block_get_number_at():
    b, a = block(), np.arange(24).reshape(2, 3, 4)
    assert b.get_number_at(0, 0, 0) == a[0, 0, 0]
    assert b.get_number_at(-1, -1, -1) == a[-1, -1, -1]
    assert b.get_number_at(hour=1, row=2, column=3) == a[1, 2, 3]


def test_block_keep_and_remove_by_position_in():
    a = np.arange(24).reshape(2, 3, 4)
    assert quiet(block().keep_by_position_in, "row", 0, to=1).as_numpy().tolist() == a[:, 0:2].tolist()
    assert quiet(block().keep_by_position_in, "column", -1).as_numpy().tolist() == a[:, :, -1:].tolist()
    assert quiet(block().remove_by_position_in, "hour", 0).as_numpy().tolist() == a[1:].tolist()


def test_block_insert_add_and_move_directions():
    a = np.arange(24).reshape(2, 3, 4)
    inserted = quiet(block().insert_numbers, 0, at_position=0, over="row")
    assert inserted.as_numpy().tolist() == np.insert(a, 0, 0, axis=1).tolist()
    added = quiet(block().add_direction, "plate", at_position=0)
    assert added.find_shape() == np.expand_dims(a, 0).shape
    moved = quiet(block().move_direction, "column", to_position=0)
    assert moved.as_numpy().tolist() == np.moveaxis(a, 2, 0).tolist()


# ====================================================================== words that give a position
def test_find_where_biggest_and_smallest_give_python_positions():
    n = numbers()
    big, small = quiet(n.find_where_biggest), quiet(n.find_where_smallest)
    assert big == int(np.argmax(VALUES)) and small == int(np.argmin(VALUES))
    assert list(n)[big] == max(VALUES) and list(n)[small] == min(VALUES)
    g, a = grid(), np.array(GRID)
    where = quiet(g.find_where_biggest)
    assert where == tuple(int(i) for i in np.unravel_index(np.argmax(a), a.shape))
    assert g[where] == a.max()
    b = block()
    assert quiet(b.find_where_smallest) == (0, 0, 0)


def test_find_positions_where_gives_python_positions():
    n = numbers()
    found = list(quiet(n.find_positions_where, is_above=4))
    assert found == np.flatnonzero(np.array(VALUES) > 4).tolist()
    assert [list(n)[p] for p in found] == [v for v in VALUES if v > 4]


def test_find_bin_of_each_is_numpy_digitize():
    values, edges = [1, 12, 25, 49], [0, 10, 20, 50]
    found = list(quiet(sdata.number_list(*values).find_bin_of_each, edges=edges))
    assert found == np.digitize(values, edges).tolist()  # a bin number, as NumPy digitize numbers bins


def test_find_each_peak_that_gives_scipy_positions():
    from scipy import signal

    values = [0, 3, 0, 1, 5, 1, 0, 2, 0]
    peaks = quiet(sdata.number_list(*values).find_each_peak_that)
    positions = list(peaks.get_column("position"))
    assert positions == signal.find_peaks(np.array(values, dtype=float))[0].tolist()
    assert [values[p] for p in positions] == list(peaks.get_column("value"))


def test_add_row_number_column_starts_at_0_as_enumerate(frame):
    made = quiet(sdata.get_example("marks").add_row_number_column, "n")
    assert column(made, "n") == [i for i, _ in enumerate(frame["marks"])]
    made = quiet(sdata.get_example("marks").add_row_number_column, "n", for_each_group_in="name")
    assert column(made, "n") == frame.groupby("name", sort=False).cumcount().tolist()


def test_add_run_number_column_starts_at_0_as_polars_rle_id():
    table = sdata.table({"v": ["a", "a", "b", "a", "a"]})
    made = quiet(table.add_run_number_column, "run", from_column="v")
    assert column(made, "run") == [0, 0, 1, 2, 2]


def test_position_of_text_is_python_str_find(frame):
    made = quiet(sdata.get_example("marks").add_column_with_part_of_text, "where", from_column="name",
                 position_of="a")
    expected = [n.find("a") for n in frame["name"]]
    found = [None if v != v else int(v) for v in made.get_column("where")]  # an empty cell where there is no "a"
    assert found == [e if e >= 0 else None for e in expected]
    assert any(e > 0 for e in expected) and any(e < 0 for e in expected)


def _first_label(text):
    lines = text.splitlines()
    header = next(i for i, line in enumerate(lines) if line.split()[:2] == ["name", "class"])
    return lines[header + 1].split()[0]


def test_printed_rows_are_numbered_from_0(marks):
    assert _first_label(said(marks.show_first_rows, 3)) == "0"
    assert _first_label(said(marks.show_last_rows, 1)) == "53"
    assert _first_label(repr(marks)) == "0"
    assert _first_label(said(marks.show, rows=[5])) == "5"


def test_show_rows_with_outliers_points_to_python_positions():
    table = sdata.table({"x": [1.0, 2.0, 1.5, 2.5, 100.0, 1.8]})
    shown = said(table.show_rows_with_outliers, "x")
    assert "remove_rows_by_position(4)" in shown


def test_show_differences_from_names_the_row_from_0():
    one = sdata.table({"x": [1, 2, 3]})
    two = sdata.table({"x": [1, 2, 4]})
    shown = said(one.show_differences_from, two)
    assert "counted from 0" in shown
    assert shown.splitlines()[-1].lstrip().startswith("2 ")


def test_messages_say_count_from_0(marks):
    with pytest.raises(IndexError, match=r"count from 0, as in Python"):
        marks.keep_rows_by_position(100)
    with pytest.raises(IndexError, match=r"count from 0, as in Python"):
        numbers().get_number_at(5)


# ====================================================================== chart panels and layers
def test_get_numbers_drawn_counts_panels_and_layers_from_0():
    import matplotlib

    matplotlib.use("Agg")
    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")
    chart.draw_one_chart_for_each_group_in("class")
    drawn = quiet(chart.get_numbers_drawn).as_pandas()
    assert sorted(set(drawn["panel"])) == [0, 1, 2]  # three panels: 0, 1, 2 as fig.axes[0], [1], [2]
    assert set(drawn["layer"]) == {0}  # one layer on each panel, the first
    one = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks").draw_lines(x="hours", y="marks")
    drawn = quiet(one.get_numbers_drawn).as_pandas()
    assert sorted(set(drawn["panel"])) == [0] and sorted(set(drawn["layer"])) == [0, 1]


def test_read_back_tables_count_panels_from_0_and_leave_the_whole_page_empty():
    import matplotlib

    matplotlib.use("Agg")
    a = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks", colour="class")
    b = sdata.chart(sdata.get_example("marks")).draw_dots(x="height", y="marks", colour="class")
    page = quiet(sdata.put_side_by_side, a, b, with_one_legend=True)
    text = quiet(page.get_text_drawn).as_pandas()
    legend = text[text["part"] == "legend entry"]
    assert len(legend) == 3 and legend["panel"].isna().all()  # the whole page: an empty panel cell, not 0
    titled = text[text["part"].isin(["x label", "y label"])]
    assert sorted(set(titled["panel"].dropna().astype(int))) == [0, 1]
    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")
    chart.draw_one_chart_for_each_group_in("class")
    scales = quiet(chart.get_scales_drawn).as_pandas()
    first_y = scales[(scales["panel"] == 0) & (scales["scale"] == "y")]
    assert first_y["shared with"].iloc[0] == "1, 2"
