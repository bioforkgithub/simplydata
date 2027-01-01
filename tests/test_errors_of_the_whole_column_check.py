"""Errors found when every whole-column operation of pandas and Polars was tried beside simplydata (2027-01-01)."""

import pandas as pd
import polars as pl
import pytest

import simplydata as sdata

ENGINES = pytest.mark.parametrize("fast", [False, True])


def make(fast, **columns):
    return sdata.table(pd.DataFrame(columns), fast=fast)


def column(table, name):
    return [None if pd.isna(v) else v for v in table.as_pandas()[name]]


# ---------------------------------------------------------------- pieces of a pattern in replace_text_in
@ENGINES
@pytest.mark.parametrize("new, polars_new", [
    (r"\2 \1", "$2 $1"), (r"\g<2>, \g<1>", "$2, $1"), (r"[\0]", "[$0]"), (r"\g<1>0", "${1}0"), (r"$1 \1", "$$1 $1"),
])
def test_pieces_are_those_of_pandas_and_polars(fast, new, polars_new):
    names, pattern = ["Ann Lee", "Bo Dahl", "Cy", "Åse Øy", None], r"(\w+) (\w+)"
    table = make(fast, name=names)
    table.replace_text_in("name", matches_pattern=pattern, with_value=new)
    wanted = pl.Series(names).str.replace_all(pattern, polars_new).to_list()
    assert column(table, "name") == wanted
    if r"\0" not in new:  # Python reads \0 as another sign; pandas on pyarrow as everything found
        parent = pd.Series(names, dtype=object).str.replace(pattern, new, regex=True)
        assert [None if pd.isna(v) else v for v in parent] == wanted


@ENGINES
def test_a_named_piece_and_capitals(fast):
    table = make(fast, name=["ann LEE"])
    table.replace_text_in("name", matches_pattern=r"(?P<first>[a-z]+) (?P<last>[a-z]+)",
                          with_value=r"\g<last> \g<first>", capitals_matter=False)
    assert column(table, "name") == ["LEE ann"]


@ENGINES
def test_a_piece_that_found_nothing_is_empty_text(fast):
    table = make(fast, s=["ab", "a"])
    table.replace_text_in("s", matches_pattern=r"a(b)?", with_value=r"[\1]")
    assert column(table, "s") == ["[b]", "[]"]


@ENGINES
@pytest.mark.parametrize("pattern, new", [(r"\w+", r"\1"), (r"(\w+)", r"\2"), (r"(\w+)", r"\g<last>")])
def test_a_piece_the_pattern_lacks_stops_with_advice(fast, pattern, new):
    table = make(fast, s=["ab"])
    with pytest.raises(sdata.SimplydataError, match="asks for the piece"):
        table.replace_text_in("s", matches_pattern=pattern, with_value=new)
    assert column(table, "s") == ["ab"]


@ENGINES
def test_other_signs_stand_for_themselves(fast):
    table = make(fast, s=["a b"])
    table.replace_text_in("s", matches_pattern=r"(a) (b)", with_value=r"\\1 c:\new $2 ${1}")
    assert column(table, "s") == [r"\1 c:\new $2 ${1}"]
    for capitals in (True, False):  # plain old text: nothing is a piece
        table = make(fast, s=["a b"])
        table.replace_text_in("s", "a", with_value=r"\1$1", capitals_matter=capitals)
        assert column(table, "s") == [r"\1$1 b"]


# ---------------------------------------------------------------- notes: no silent empty cells
@ENGINES
@pytest.mark.parametrize("how, cells", [
    (dict(formula="log(z)"), "1 cell"), (dict(formula="1 / z"), "1 cell"), (dict(formula="sqrt(z - 1)"), "1 cell"),
    (dict(by_dividing=["a", "z"]), "1 cell"), (dict(from_column="a", divide_by="z"), "1 cell"),
    (dict(from_column="a", divide_by=0), "3 cells"),
])
def test_a_cell_without_an_answer_is_told(fast, how, cells, capsys):
    table = make(fast, z=[0.0, 1.0, None], a=[1.0, 2.0, 3.0])
    capsys.readouterr()
    table.add_column("new", **how)
    assert f'Note: {cells} of "new" ' in capsys.readouterr().out


@ENGINES
def test_no_note_for_cells_that_were_empty(fast, capsys):
    table = make(fast, z=[2.0, 1.0, None], a=[1.0, None, 3.0])
    capsys.readouterr()
    table.add_column("new", "log(z) + a")
    table.change_column("z", "z * 2")
    assert "Note" not in capsys.readouterr().out


@ENGINES
def test_the_note_counts_only_the_rows_of_in_rows_where(fast, capsys):
    table = make(fast, z=[0.0, 0.0, 1.0], k=[1, 2, 3])
    capsys.readouterr()
    table.change_column("z", "log(z)", in_rows_where="k >= 2")
    assert 'Note: 1 cell of "z" has no answer' in capsys.readouterr().out
    assert column(table, "z") == [0, None, 0]


@ENGINES
def test_joined_text_says_that_an_empty_cell_was_left_out(fast, capsys):
    table = make(fast, a=["x", "x", None], b=["y", None, None])
    capsys.readouterr()
    table.add_column("new", by_joining_text=["a", "b"], separator="-")
    assert "Note: 1 row has an empty cell in a or b; the text there joins only the filled cells." in capsys.readouterr().out
    assert column(table, "new") == ["x-y", "x", None]
    table = make(fast, a=["x"], b=["y"])
    table.add_column("new", by_joining_text=["a", "b"])
    assert "Note" not in capsys.readouterr().out


@ENGINES
def test_the_rolling_sentence_is_true_for_rows_of_one_day(fast, capsys):
    table = make(fast, day=pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-03"]), x=[1, 2, 3])
    table.add_rolling_column("new", from_column="x", window="7 days", show="total", sorted_by="day")
    assert column(table, "new") == [1, 3, 6]  # pandas rolling("7D")
    said = capsys.readouterr().out
    assert "up to and including this row, counted by day" in said and "this row's day" not in said


# ---------------------------------------------------------------- found by chance on one Mac of GitHub (2026-12-31)
def test_an_excel_file_is_closed_after_a_wrong_sheet(tmp_path):
    import gc
    import warnings

    path = tmp_path / "lab.xlsx"
    make(False, a=[1]).save(path)
    gc.collect()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with pytest.raises(sdata.SimplydataError, match="Sheets you have"):
            sdata.table(path, sheet="nope")
        gc.collect()
    assert not [w for w in caught if "unclosed file" in str(w.message) and "lab.xlsx" in str(w.message)]


@pytest.mark.parametrize("inside", [b"not excel", b"PK\x03\x04 broken"])
@pytest.mark.parametrize("sheet", [None, "all", "marks"])
def test_a_file_that_is_not_excel_inside_stops_with_advice(tmp_path, inside, sheet):
    path = tmp_path / "lab.xlsx"
    path.write_bytes(inside)
    with pytest.raises(sdata.SimplydataError, match="could not be opened as an Excel file"):
        sdata.table(path, sheet=sheet)


def test_a_later_prompt_line_in_the_same_place_in_memory_shows_the_table(monkeypatch):
    """A later line may get the id of the frame before it; here every frame has the same id, as happened by chance."""
    import code
    import contextlib
    import io

    from simplydata import _shown_once

    monkeypatch.setattr(_shown_once, "id", lambda thing: 1, raising=False)
    shell, out = code.InteractiveInterpreter({"sdata": sdata}), io.StringIO()
    with contextlib.redirect_stdout(out):
        shell.runsource('t = sdata.get_example("marks")')
        shell.runsource("t.show_first_rows(2)", symbol="single")
        shell.runsource("first = t.show_first_rows(2)", symbol="single")
        shell.runsource("first", symbol="single")
    assert out.getvalue().count("(shown above)") == 1
    assert out.getvalue().count("simplydata table: 2 rows") == 1
