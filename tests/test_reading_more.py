"""Reading more: several files at once, web addresses, reading options, Word/SPSS/Stata, table.show()."""

import functools
import http.server
import sys
import threading

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata import _data
from simplydata.table._base import BaseTable


@pytest.fixture(params=[False, True], ids=["pandas", "polars"])
def fast(request):
    if request.param:
        pytest.importorskip("polars")
    return request.param


def as_pandas(table):
    return table.as_pandas()


def engine_of(fast):
    return "Polars" if fast else "pandas"


# ---------------------------------------------------------------- several files
@pytest.fixture
def folder(tmp_path, marks):
    data = tmp_path / "data"
    data.mkdir()
    # Natural order: 2 before 10.
    marks.iloc[:8].to_csv(data / "class_2.csv", index=False)
    marks.iloc[8:16].to_csv(data / "class_10.csv", index=False)
    marks.iloc[16:].to_csv(data / "class_1.csv", index=False)
    return data


def test_pattern_stacks_files_with_file_column(folder, marks, fast, capsys):
    table = sdata.table(str(folder / "*.csv"), fast=fast)
    out = capsys.readouterr().out
    assert "Read 3 files and stacked them: 24 rows" in out and '"file"' in out
    assert table._engine == engine_of(fast)
    got = as_pandas(table)
    assert list(got.columns) == ["file", *marks.columns]
    assert list(dict.fromkeys(got["file"])) == ["class_1.csv", "class_2.csv", "class_10.csv"]
    expected = pd.concat([marks.iloc[16:], marks.iloc[:8], marks.iloc[8:16]], ignore_index=True)
    pd.testing.assert_frame_equal(got.drop(columns="file"), expected, check_dtype=False)


def test_folder_stacks_every_readable_file(folder, marks, fast):
    (folder / "notes.md").write_text("not data")
    (folder / "~$lock.csv").write_text("x")  # Excel lock files are left out
    table = sdata.table(folder, fast=fast)
    got = as_pandas(table)
    assert len(got) == len(marks)
    assert set(got["file"]) == {"class_1.csv", "class_2.csv", "class_10.csv"}
    assert sdata.table(str(folder) + "/", fast=fast)._engine == engine_of(fast)


def test_stacked_table_has_undo(folder, fast):
    table = sdata.table(str(folder / "*.csv"), fast=fast)
    n = len(table)
    table.sort_by("marks")
    table.undo()
    assert as_pandas(table)["file"].iloc[0] == "class_1.csv" and len(table) == n
    table.start_again()
    assert len(table) == n


def test_different_columns_give_friendly_error(folder, marks):
    marks.drop(columns="height").assign(weight=1).to_csv(folder / "class_3.csv", index=False)
    with pytest.raises(SimplydataError) as problem:
        sdata.table(folder)
    text = str(problem.value)
    assert 'class_3.csv has no column "height"' in text
    assert 'class_3.csv has an extra column "weight"' in text
    assert "Columns in class_1.csv" in text and "/*.csv" in text


def test_column_order_may_differ(folder, marks, fast):
    marks[list(reversed(marks.columns))].to_csv(folder / "class_20.csv", index=False)
    got = as_pandas(sdata.table(folder, fast=fast))
    assert list(got.columns) == ["file", *marks.columns]
    assert len(got) == 2 * len(marks)


def test_numbers_and_text_mixed_become_text(tmp_path, fast, capsys):
    (tmp_path / "a.csv").write_text("site,depth\nX,1\nY,2\n")
    (tmp_path / "b.csv").write_text("site,depth\nZ,deep\n")
    got = as_pandas(sdata.table(str(tmp_path / "*.csv"), fast=fast))
    assert "holds numbers in some files and text in others" in capsys.readouterr().out
    assert got["depth"].tolist() == ["1", "2", "deep"]


def test_existing_file_column_is_kept(tmp_path, capsys):
    (tmp_path / "a.csv").write_text("file,x\nq,1\n")
    (tmp_path / "b.csv").write_text("file,x\nr,2\n")
    got = as_pandas(sdata.table(tmp_path))
    assert list(got.columns) == ["from_file", "file", "x"]
    assert '"from_file"' in capsys.readouterr().out


def test_subfolders_named_in_file_column(tmp_path):
    for year in ("2025", "2026"):
        (tmp_path / year).mkdir()
        (tmp_path / year / "rain.csv").write_text("day,rain\n1,2.5\n")
    got = as_pandas(sdata.table(str(tmp_path / "**" / "*.csv")))
    assert got["file"].tolist() == ["2025/rain.csv", "2026/rain.csv"]


def test_no_matching_files(tmp_path, folder):
    with pytest.raises(SimplydataError, match="No files match") as problem:
        sdata.table(str(folder / "*.xlsx"))
    assert "class_1.csv" in str(problem.value)
    with pytest.raises(SimplydataError, match="does not exist"):
        sdata.table(str(tmp_path / "nowhere" / "*.csv"))
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(SimplydataError, match="no files simplydata can read"):
        sdata.table(empty)


# ---------------------------------------------------------------- Excel: every sheet
@pytest.fixture
def workbook(tmp_path, marks):
    path = tmp_path / "lab.xlsx"
    with pd.ExcelWriter(path) as writer:
        marks.iloc[:12].to_excel(writer, sheet_name="2025", index=False)
        marks.iloc[12:].to_excel(writer, sheet_name="2026", index=False)
        pd.DataFrame().to_excel(writer, sheet_name="notes", index=False)
    return path


def test_all_sheets_stacked(workbook, marks, fast, capsys):
    table = sdata.table(workbook, sheet="all", fast=fast)
    out = capsys.readouterr().out
    assert 'Note: sheet "notes" is empty' in out and "Read 2 sheets" in out
    assert table._engine == engine_of(fast)
    got = as_pandas(table)
    assert list(got.columns) == ["sheet", *marks.columns]
    assert got["sheet"].tolist() == ["2025"] * 12 + ["2026"] * 12
    pd.testing.assert_frame_equal(got.drop(columns="sheet"), marks, check_dtype=False)


def test_all_sheets_of_several_files(tmp_path, workbook, marks):
    import shutil

    workbook.rename(tmp_path / "a.xlsx")
    shutil.copy(tmp_path / "a.xlsx", tmp_path / "b.xlsx")
    got = as_pandas(sdata.table(str(tmp_path / "*.xlsx"), sheet="all"))
    assert list(got.columns[:2]) == ["file", "sheet"]
    assert len(got) == 2 * len(marks)


def test_sheets_with_different_columns(tmp_path, marks):
    path = tmp_path / "mixed.xlsx"
    with pd.ExcelWriter(path) as writer:
        marks.to_excel(writer, sheet_name="one", index=False)
        marks.drop(columns="test").to_excel(writer, sheet_name="two", index=False)
    with pytest.raises(SimplydataError, match='sheet "two" has no column "test"') as problem:
        sdata.table(path, sheet="all")
    assert 'sheet="one"' in str(problem.value)


def test_wrong_sheet_mentions_all(workbook):
    with pytest.raises(SimplydataError, match='sheet="all"'):
        sdata.table(workbook, sheet="2027")


# ---------------------------------------------------------------- reading options
EUROPEAN = "Notes from the lab\nexported 2026\nsite;rain;count\nBergen;3,5;1.200\nOslo;-;15\nTromsø;0,25;NA\n"


def test_european_csv(tmp_path):
    path = tmp_path / "lab.csv"
    path.write_text(EUROPEAN, encoding="utf-8")
    expected = pd.read_csv(path, sep=";", decimal=",", thousands=".", na_values=["NA", "-"], skiprows=2)
    got = as_pandas(sdata.table(path, separator=";", decimal_mark=",", thousands_mark=".",
                                empty_values=["NA", "-"], skip_rows=2))
    pd.testing.assert_frame_equal(got, expected, check_dtype=False)
    assert got["rain"].tolist()[0] == 3.5 and got["count"].tolist()[:2] == [1200, 15]
    # The separator is found on its own too.
    again = as_pandas(sdata.table(path, decimal_mark=",", thousands_mark=".", empty_values=["NA", "-"], skip_rows=2))
    pd.testing.assert_frame_equal(again, expected, check_dtype=False)


def test_european_csv_fast_engine(tmp_path):
    pl = pytest.importorskip("polars")
    path = tmp_path / "lab.csv"
    path.write_text("site;rain\nBergen;3,5\nOslo;-\n", encoding="utf-8")
    table = sdata.table(path, decimal_mark=",", empty_values="-", fast=True)
    assert table._engine == "Polars"
    expected = pl.read_csv(path, separator=";", decimal_comma=True, null_values=["-"])
    assert table.as_polars().equals(expected)
    # thousands_mark is read by pandas and handed to Polars.
    path.write_text("site;n\nBergen;1.200\n", encoding="utf-8")
    table = sdata.table(path, decimal_mark=",", thousands_mark=".", fast=True)
    assert table._engine == "Polars" and table.as_pandas()["n"].tolist() == [1200]


def test_tab_separator_and_encoding(tmp_path, fast):
    path = tmp_path / "old.txt"
    path.write_bytes("place\tvalue\nTromsø\t1\n".encode("latin-1"))
    with pytest.raises(SimplydataError, match='encoding="latin-1"'):
        sdata.table(path, separator="tab")
    got = as_pandas(sdata.table(path, separator="tab", encoding="latin-1", fast=fast))
    assert got["place"].tolist() == ["Tromsø"]


def test_excel_reading_options(tmp_path):
    path = tmp_path / "lab.xlsx"
    pd.DataFrame({"a": ["title", "site", "Bergen", "Oslo"], "b": [None, "rain", "1", "-"]}).to_excel(
        path, index=False, header=False)
    got = as_pandas(sdata.table(path, skip_rows=1, empty_values="-"))
    expected = pd.read_excel(path, skiprows=1, na_values=["-"])
    pd.testing.assert_frame_equal(got, expected, check_dtype=False)
    assert got["site"].tolist() == ["Bergen", "Oslo"] and pd.isna(got["rain"].iloc[1])


@pytest.mark.parametrize("options, message", [
    ({"decimal_mark": ";"}, 'decimal_mark= should be "." or ","'),
    ({"thousands_mark": "."}, "same as the decimal mark"),
    ({"thousands_mark": "abc"}, "one character"),
    ({"empty_values": [None]}, "empty_values="),
    ({"skip_rows": -1}, "skip_rows="),
    ({"skip_rows": 1.5}, "skip_rows="),
    ({"separator": ""}, "separator="),
    ({"encoding": "klingon"}, 'does not know the encoding "klingon"'),
    ({"table_number": 0}, "table_number="),
])
def test_reading_option_errors(tmp_path, options, message):
    path = tmp_path / "x.csv"
    path.write_text("a\n1\n")
    with pytest.raises(SimplydataError, match=message):
        sdata.table(path, **options)


def test_reading_option_for_wrong_file(tmp_path, marks):
    marks.to_parquet(tmp_path / "m.parquet")
    with pytest.raises(SimplydataError, match="skip_rows= is for CSV"):
        sdata.table(tmp_path / "m.parquet", skip_rows=1)
    with pytest.raises(SimplydataError, match="already a table"):
        sdata.table(marks, decimal_mark=",")
    with pytest.raises(SimplydataError, match="no option called"):
        sdata.table(tmp_path / "m.parquet", decimal=",")


def test_reading_options_for_charts(tmp_path):
    path = tmp_path / "lab.csv"
    path.write_text("site;rain\nBergen;3,5\n")
    data = _data.load(path, options=_data.reading_options(decimal_mark=","))
    assert data["rain"].tolist() == [3.5]


def test_parser_problem_is_friendly(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text('a,b\n1,"2\n')
    with pytest.raises(SimplydataError, match="could not split"):
        sdata.table(path, separator=",")


# ---------------------------------------------------------------- web addresses
@pytest.fixture
def website(tmp_path, marks):
    site = tmp_path / "site"
    site.mkdir()
    marks.to_csv(site / "marks.csv", index=False)
    marks.to_excel(site / "marks.xlsx", index=False)
    marks.to_parquet(site / "marks.parquet")
    marks.to_json(site / "marks.json", orient="records")
    (site / "export").write_text(marks.to_csv(index=False))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


@pytest.mark.network  # a local server on 127.0.0.1 only (tests/conftest.py)
@pytest.mark.parametrize("name", ["marks.csv", "marks.xlsx", "marks.parquet", "marks.json"])
def test_read_from_web_address(website, marks, name, fast, capsys):
    table = sdata.table(f"{website}/{name}", fast=fast)
    assert "Downloaded " + name in capsys.readouterr().out
    assert table._engine == engine_of(fast)
    pd.testing.assert_frame_equal(as_pandas(table), marks, check_dtype=False)


@pytest.mark.network  # a local server on 127.0.0.1 only (tests/conftest.py)
def test_web_address_without_file_type(website, marks, capsys):
    got = as_pandas(sdata.table(f"{website}/export"))
    assert "reads it as CSV text" in capsys.readouterr().out
    pd.testing.assert_frame_equal(got, marks, check_dtype=False)
    got = as_pandas(sdata.table(f"{website}/export?format=csv"))
    assert len(got) == len(marks)


@pytest.mark.network  # a local server on 127.0.0.1 only (tests/conftest.py)
def test_web_address_not_found(website):
    with pytest.raises(SimplydataError, match="404"):
        sdata.table(f"{website}/nothing.csv")


def test_offline_is_friendly(monkeypatch):
    import urllib.error
    import urllib.request

    def offline(*args, **kwargs):
        raise urllib.error.URLError("no internet")

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", offline)
    with pytest.raises(SimplydataError, match="Check that you are online"):
        sdata.table("https://example.org/data.csv")


# ---------------------------------------------------------------- Word, SPSS, Stata
def write_docx(path, tables):
    docx = pytest.importorskip("docx")
    document = docx.Document()
    document.add_paragraph("Table 1. Marks")
    for frame in tables:
        word_table = document.add_table(rows=len(frame) + 1, cols=len(frame.columns))
        for j, name in enumerate(frame.columns):
            word_table.cell(0, j).text = str(name)
        for i, row in enumerate(frame.itertuples(index=False), 1):
            for j, value in enumerate(row):
                word_table.cell(i, j).text = str(value)
        document.add_paragraph("")
    document.save(path)


def test_word_tables(tmp_path, marks, fast, capsys):
    path = tmp_path / "report.docx"
    small = marks.iloc[:5]
    write_docx(path, [small, small.drop(columns="height"), small])
    table = sdata.table(path, fast=fast)
    assert '"report.docx" has 3 tables; reading table 1' in capsys.readouterr().out
    assert table._engine == engine_of(fast)
    pd.testing.assert_frame_equal(as_pandas(table), small.reset_index(drop=True), check_dtype=False)
    second = as_pandas(sdata.table(path, table_number=2))
    assert list(second.columns) == [c for c in marks.columns if c != "height"]
    with pytest.raises(SimplydataError, match="has 3 tables, so there is no table 4"):
        sdata.table(path, table_number=4)
    with pytest.raises(SimplydataError, match="table 2 has no column"):
        sdata.table(path, table_number="all")


def test_word_tables_all_and_decimal_comma(tmp_path):
    path = tmp_path / "eu.docx"
    frame = pd.DataFrame({"site": ["Bergen", "Oslo"], "rain": ["3,5", "-"]})
    write_docx(path, [frame, frame])
    got = as_pandas(sdata.table(path, table_number="all", decimal_mark=",", empty_values="-"))
    assert got["table"].tolist() == [1, 1, 2, 2]
    assert got["rain"].iloc[0] == 3.5 and pd.isna(got["rain"].iloc[1])


def test_word_without_tables(tmp_path):
    docx = pytest.importorskip("docx")
    document = docx.Document()
    document.add_paragraph("No tables here.")
    document.save(tmp_path / "plain.docx")
    with pytest.raises(SimplydataError, match="has no tables"):
        sdata.table(tmp_path / "plain.docx")


def test_spss_and_stata(tmp_path, marks, fast):
    pyreadstat = pytest.importorskip("pyreadstat")
    pyreadstat.write_sav(marks, str(tmp_path / "survey.sav"))
    table = sdata.table(tmp_path / "survey.sav", fast=fast)
    assert table._engine == engine_of(fast)
    pd.testing.assert_frame_equal(as_pandas(table), pd.read_spss(tmp_path / "survey.sav"), check_dtype=False)
    marks = marks.rename(columns={"class": "group"})  # "class" is not a Stata name
    marks.to_stata(tmp_path / "survey.dta", write_index=False)
    got = as_pandas(sdata.table(tmp_path / "survey.dta", fast=fast))
    pd.testing.assert_frame_equal(got, pd.read_stata(tmp_path / "survey.dta"), check_dtype=False)
    assert got["marks"].tolist() == marks["marks"].tolist()
    with pytest.raises(SimplydataError, match="is for CSV"):
        sdata.table(tmp_path / "survey.dta", empty_values="-")


def test_install_hints(tmp_path, monkeypatch):
    (tmp_path / "a.docx").write_bytes(b"x")
    (tmp_path / "a.sav").write_bytes(b"x")
    monkeypatch.setitem(sys.modules, "docx", None)
    monkeypatch.setitem(sys.modules, "pyreadstat", None)
    with pytest.raises(SimplydataError, match=r'pip install "simplydata\[files\]"'):
        sdata.table(tmp_path / "a.docx")
    with pytest.raises(SimplydataError, match=r"needs pyreadstat"):
        sdata.table(tmp_path / "a.sav")


# ---------------------------------------------------------------- table.show()
# These call BaseTable.show (the display word in table/_base.py) directly, so they test it
# even while another word group (rows.py) also defines a show() that comes first.
def show(table, *args, **kwargs):
    return BaseTable.show(table, *args, **kwargs)


@pytest.fixture(params=["pandas", "polars"])
def marks_table(request, marks):
    if request.param == "polars":
        pl = pytest.importorskip("polars")
        return sdata.table(marks, fast=True)
    return sdata.table(marks)


def test_tables_have_show(marks_table):
    assert callable(marks_table.show)


def test_show_whole_table(marks_table, marks, capsys):
    assert show(marks_table) is None
    out = capsys.readouterr().out
    assert "24 rows, 5 columns." in out
    assert "…" not in out and "..." not in out  # nothing hidden
    for name in marks["name"].unique():
        assert out.count(name) == (marks["name"] == name).sum()


def test_show_some_rows(marks_table, capsys):
    show(marks_table, rows=3)
    out = capsys.readouterr().out
    assert "Showing 3 of 24 rows, 5 columns." in out and "Dina" not in out
    show(marks_table, rows=100)
    assert "24 rows, 5 columns." in capsys.readouterr().out
    with pytest.raises(SimplydataError, match="whole number"):
        show(marks_table, rows="ten")
    with pytest.raises(SimplydataError, match="no option called"):
        show(marks_table, row=3)


def test_show_big_table(capsys):
    table = sdata.table({"x": np.arange(1500)})
    show(table)
    out = capsys.readouterr().out
    assert "This table has 1500 rows; showing the first 1000" in out
    assert "Showing 1000 of 1500 rows" in out
    assert "999" in out and "1000  1000" not in out


def test_example_table_shows(capsys):
    show(sdata.table(sdata.get_example("marks")), rows=2)
    assert "Showing 2 of 54 rows" in capsys.readouterr().out


# ---------------------------------------------------------------- blank lines: the same table on both engines
@pytest.mark.parametrize("text, rows", [
    ("a,b,c\n1,2,3\n\n7,8,9\n", [[1, 2, 3], [7, 8, 9]]),                            # a blank line is skipped
    ("a,b,c\n1,2,3\n7,8,9\n\n\n", [[1, 2, 3], [7, 8, 9]]),                           # blank lines at the end too
    ("a,b,c\n1,2,3\n,,\n7,8,9\n", [[1, 2, 3], [None, None, None], [7, 8, 9]]),       # a row of empty fields stays
    ("a,b,c\n1,2,3\n\n,,\n7,8,9\n", [[1, 2, 3], [None, None, None], [7, 8, 9]]),     # both in one file
    ("a,b\r\n1,2\r\n\r\n3,4\r\n", [[1, 2], [3, 4]]),                                 # Windows line ends
])
def test_blank_lines_are_skipped_on_both_engines(tmp_path, text, rows):
    path = tmp_path / "blank.csv"
    path.write_bytes(text.encode("utf-8"))
    on_pandas = sdata.table(path).as_pandas()
    on_polars = sdata.table(path, fast=True)
    assert on_polars._engine == "Polars"
    on_polars = on_polars.as_pandas()
    pd.testing.assert_frame_equal(on_polars, on_pandas)
    got = on_pandas.astype(object).where(on_pandas.notna(), None).values.tolist()
    assert got == rows
    # pandas read_csv itself: blank lines skipped (skip_blank_lines=True), a line of empty fields kept
    assert len(on_pandas) == len(pd.read_csv(path))


def test_blank_lines_with_note_lines_and_skip_rows(tmp_path):
    path = tmp_path / "logger.csv"
    path.write_text("# logger v1\na,b,c\n1,2,3\n#note\n4,5,6\n\n7,8,9\n", encoding="utf-8")
    on_pandas = sdata.table(path, skip_lines_starting_with="#").as_pandas()
    on_polars = sdata.table(path, skip_lines_starting_with="#", fast=True).as_pandas()
    pd.testing.assert_frame_equal(on_polars, on_pandas)
    assert on_pandas.values.tolist() == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


# ---------------------------------------------------------------- R's .rds files: R's own readRDS (simplydata[r])
_R_FRAME = """data.frame(
  weight = c(1.5, 2, NA, 4.25),
  count = c(1L, NA, 3L, 4L),
  site = c("north", NA, "east", "south"),
  dose = factor(c("low", "high", NA, "low"), levels = c("low", "high")),
  day = as.Date(c("2024-01-02", NA, "2024-03-04", "2024-12-31")),
  stringsAsFactors = FALSE)"""


def _r():
    from simplydata._r import _STATE

    return _STATE["r"]


def _save_rds(code, path, compress=True):
    """Write an .rds file with R's own saveRDS (the test's file; simplydata itself never writes one)."""
    ro = _r()
    ro.r["saveRDS"](ro.r(code), file=str(path), compress=compress)


@pytest.mark.parametrize("compress", [True, "bzip2", "xz", False], ids=["gzip", "bzip2", "xz", "none"])
def test_an_rds_file_is_read_by_r_itself(needs_r, tmp_path, fast, compress, capsys):
    path = tmp_path / "results.rds"
    _save_rds(_R_FRAME, path, compress)
    table = sdata.table(path, fast=fast)
    said = capsys.readouterr().out
    got = as_pandas(table)
    # what R itself says about the file
    ro = _r()
    r_frame = ro.r["readRDS"](str(path))
    names = [str(n) for n in ro.r["names"](r_frame)]
    rows = int(ro.r["nrow"](r_frame)[0])
    missing = [int(n) for n in ro.r("function(x) colSums(is.na(x))")(r_frame)]
    as_text = ro.r("function(x) lapply(x, function(v) ifelse(is.na(v), NA, as.character(v)))")(r_frame)
    assert list(got.columns) == names == ["weight", "count", "site", "dose", "day"]
    assert len(got) == rows == 4
    assert got.isna().sum().tolist() == missing == [1, 1, 1, 1, 1]
    assert got["weight"].tolist()[:2] == [float(v) for v in as_text[0][:2]]
    assert got["weight"].tolist()[3] == float(as_text[0][3])
    assert [None if pd.isna(v) else int(v) for v in got["count"]] == [
        None if v is ro.NA_Character else int(v) for v in as_text[1]]
    assert [None if pd.isna(v) else v for v in got["site"]] == [
        None if v is ro.NA_Character else str(v) for v in as_text[2]]
    # a factor becomes categories in the order of R's levels, as get_example(from_r_package=) makes them
    assert list(got["dose"].cat.categories) == [str(v) for v in ro.r["levels"](r_frame[3])] == ["low", "high"]
    assert [None if pd.isna(v) else v for v in got["dose"]] == [
        None if v is ro.NA_Character else str(v) for v in as_text[3]]
    # a date stays a date
    assert pd.api.types.is_datetime64_any_dtype(got["day"])
    assert [None if pd.isna(v) else v.strftime("%Y-%m-%d") for v in got["day"]] == [
        None if v is ro.NA_Character else str(v) for v in as_text[4]]
    assert "readRDS: 4 rows, 5 columns" in said
    for value in ("north", "east", "south", "4.25"):  # the note never shows the data
        assert value not in said


@pytest.mark.parametrize("code, holds", [
    ("list(a = 1, b = 'x')", "list"),
    ("c(1, 2, 3)", "numeric"),
    ("lm(dist ~ speed, data = cars)", "lm"),
])
def test_an_rds_file_that_is_not_a_data_frame_stops_with_advice(needs_r, tmp_path, code, holds):
    path = tmp_path / "model.rds"
    _save_rds(code, path)
    with pytest.raises(SimplydataError) as error:
        sdata.table(path)
    message = str(error.value)
    assert f'holds an R "{holds}", not a data frame' in message
    assert "as.data.frame" in message and "saveRDS" in message


@pytest.mark.parametrize("version, reads", [((4, 3, 3), False), ((3, 6, 0), False), ((4, 4, 0), True)])
def test_an_rds_file_is_refused_on_r_older_than_4_4_0(tmp_path, monkeypatch, version, reads):
    """R before 4.4.0 could run code hidden in an .rds file (CVE-2024-27322): the version is checked before R reads
    anything. The check is faked here, so no old R is needed."""
    from simplydata import _r
    from simplydata.data import from_r

    path = tmp_path / "results.rds"
    path.write_bytes(b"not read")
    read = []
    monkeypatch.setattr(_r, "need_r", lambda *a, **k: None)
    monkeypatch.setattr(from_r, "_r_version", lambda: version)

    def reading(code, **values):
        read.append(values.get("path"))
        raise SimplydataError("R read it")

    monkeypatch.setattr(_r, "r_call", reading)
    with pytest.raises(SimplydataError) as error:
        sdata.table(path)
    if reads:
        assert str(error.value) == "R read it" and read == [str(path)]
    else:
        assert read == []
        assert f"Your R is version {'.'.join(map(str, version))}, which is too old to read .rds files safely" in str(
            error.value)
        assert "CVE-2024-27322" in str(error.value) and "Update R" in str(error.value)


def test_an_rds_file_without_r_says_what_to_install(tmp_path, monkeypatch):
    from simplydata import _r

    path = tmp_path / "results.rds"
    path.write_bytes(b"not read")
    monkeypatch.setattr(_r, "_STATE", {"error": "No module named 'rpy2'", "missing": "rpy2"})
    with pytest.raises(_r.RMissing) as error:
        sdata.table(path)
    message = str(error.value)
    assert message.startswith("Reading an .rds file is done by R")
    assert 'pip install "simplydata[r]"' in message and "https://cran.r-project.org" in message
    assert "write the data frame to a CSV or Parquet file" in message


@pytest.mark.parametrize("name", ["work.RData", "work.rda"])
def test_an_r_workspace_stops_with_the_saverds_advice(tmp_path, name):
    path = tmp_path / name
    path.write_bytes(b"not read")
    with pytest.raises(SimplydataError) as error:
        sdata.table(path)
    assert "is an R workspace" in str(error.value) and "saveRDS" in str(error.value)


def test_an_rds_file_is_not_downloaded(monkeypatch):
    def download(url):
        raise AssertionError("an .rds file must not be downloaded")

    monkeypatch.setattr(_data, "_download", download)
    with pytest.raises(SimplydataError) as error:
        sdata.table("https://example.org/data/results.rds")
    assert "only from your computer" in str(error.value)
    assert 'sdata.table("results.rds")' in str(error.value)


# ---------------------------------------------------------------- .rds review fixes: every kind of R column
def _read_rds_written(code, tmp_path, name="kinds.rds"):
    path = tmp_path / name
    _save_rds(code, path)
    return path, sdata.table(path).as_pandas()


def test_an_rds_column_of_lists_stops_naming_the_column_only(needs_r, tmp_path):
    path = tmp_path / "nested.rds"
    _save_rds('local({ x <- data.frame(id = 1:2); x$samples <- I(list(1:3, "q")); x })', path)
    with pytest.raises(SimplydataError) as error:
        sdata.table(path)
    message = str(error.value)
    assert 'has a column of lists, "samples"' in message
    assert "tidyr::unnest" in message and "saveRDS" in message
    assert "1:3" not in message and '"q"' not in message  # never the values


def test_a_column_of_lists_from_r_stops_for_get_example_too():
    """The same conversion serves get_example(from_r_package=): R's answer for a column of lists (only its kind)."""
    from simplydata.data import from_r

    out = {"names": np.array(["id", "samples"]),
           "columns": {"0": {"kind": np.array(["number"]), "values": np.array([1.0, 2.0]), "gone": None},
                       "1": {"kind": np.array(["list"]), "values": np.array([], dtype=str), "gone": None}}}
    with pytest.raises(SimplydataError, match='"lung" in the R package survival has a column of lists, "samples"'):
        from_r._frame(out, '"lung" in the R package survival')


def test_an_rds_column_of_64_bit_whole_numbers_stops_with_advice(needs_r, tmp_path):
    path = tmp_path / "big.rds"
    # bit64's integer64 is a double with a class: written here without the bit64 package
    _save_rds('local({ x <- data.frame(id = 1:2); x$reads <- structure(c(1, 2), class = "integer64"); x })', path)
    with pytest.raises(SimplydataError) as error:
        sdata.table(path)
    assert 'bit64 integer64), "reads"' in str(error.value)
    assert "as.character" in str(error.value) and "saveRDS" in str(error.value)


def test_rds_date_times_keep_their_time_zone(needs_r, tmp_path, capsys):
    code = ('data.frame(oslo = as.POSIXct(c("2024-03-31 01:30:00", NA, "2024-07-01 12:00:00"), tz = "Europe/Oslo"),'
            ' utc = as.POSIXct(c("2024-01-01 00:00:00", "2024-01-01 06:00:00", NA), tz = "UTC"))')
    path, got = _read_rds_written(code, tmp_path)
    assert str(got["oslo"].dt.tz) == "Europe/Oslo" and str(got["utc"].dt.tz) == "UTC"
    ro = _r()
    r_frame = ro.r["readRDS"](str(path))
    for column, number in (("oslo", 0), ("utc", 1)):  # R's own clock times in the column's zone
        shown = ro.r("function(v) ifelse(is.na(v), NA, format(v, '%Y-%m-%d %H:%M:%S'))")(r_frame[number])
        assert [None if pd.isna(v) else v.strftime("%Y-%m-%d %H:%M:%S") for v in got[column]] == [
            None if v is ro.NA_Character else str(v) for v in shown]
    assert "no time zone" not in capsys.readouterr().out


def test_rds_date_times_without_a_zone_are_said(needs_r, tmp_path, capsys):
    _, got = _read_rds_written('data.frame(at = as.POSIXct(c("2024-01-01 08:00:00", "2024-01-02 09:30:00")))',
                               tmp_path)
    assert got["at"].dt.tz is None
    assert got["at"].dt.strftime("%Y-%m-%d %H:%M:%S").tolist() == ["2024-01-01 08:00:00", "2024-01-02 09:30:00"]
    assert '"at" had no time zone in R' in capsys.readouterr().out


def test_rds_durations_become_time_spans(needs_r, tmp_path):
    code = ('data.frame(stay = as.difftime(c(1.5, NA, 3), units = "hours"),'
            ' wait = structure(c(30, 90, 3600), class = c("hms", "difftime"), units = "secs"),'
            ' gap = as.difftime(c(2, 7, 1), units = "weeks"))')
    _, got = _read_rds_written(code, tmp_path)
    assert got["stay"].tolist()[0] == pd.Timedelta(hours=1.5) and pd.isna(got["stay"][1])
    assert got["stay"][2] == pd.Timedelta(hours=3)
    assert got["wait"].tolist() == [pd.Timedelta(seconds=30), pd.Timedelta(seconds=90), pd.Timedelta(hours=1)]
    assert got["gap"].tolist() == [pd.Timedelta(weeks=2), pd.Timedelta(weeks=7), pd.Timedelta(weeks=1)]


def test_rds_row_names_logicals_and_a_tibble(needs_r, tmp_path, capsys):
    code = ('structure(data.frame(passed = c(TRUE, NA, FALSE), row.names = c("Ana", "Ben", "Cy")),'
            ' class = c("tbl_df", "tbl", "data.frame"))')
    path, got = _read_rds_written(code, tmp_path)
    ro = _r()
    r_frame = ro.r["readRDS"](str(path))
    assert list(ro.r["class"](r_frame)) == ["tbl_df", "tbl", "data.frame"]
    assert list(got.columns) == ["row name", "passed"]
    assert got["row name"].tolist() == [str(n) for n in ro.r["rownames"](r_frame)] == ["Ana", "Ben", "Cy"]
    assert got["passed"].tolist() == [True, None, False]
    assert 'Its row names are the first column, "row name".' in capsys.readouterr().out


def test_an_rds_data_frame_with_no_rows(needs_r, tmp_path):
    _, got = _read_rds_written("data.frame(weight = numeric(0), site = character(0))", tmp_path)
    assert list(got.columns) == ["weight", "site"] and len(got) == 0


@pytest.mark.parametrize("text, reads", [("4.10.0", True), ("4.4.0", True), ("4.3.3", False), ("3.6.3", False)])
def test_r_version_strings_are_compared_as_numbers(tmp_path, monkeypatch, text, reads):
    from simplydata import _r
    from simplydata.data import from_r

    assert (from_r._version_numbers(text) >= from_r.SAFE_R_FOR_RDS) == reads
    path = tmp_path / "results.rds"
    path.write_bytes(b"not read")
    asked = []
    monkeypatch.setattr(from_r, "_R_VERSION", {})
    monkeypatch.setattr(_r, "need_r", lambda *a, **k: None)

    def r_call(code, **values):
        asked.append(code)
        if "getRversion" in code:
            return np.array([text])
        raise SimplydataError("R read it")

    monkeypatch.setattr(_r, "r_call", r_call)
    for _ in range(2):
        with pytest.raises(SimplydataError) as error:
            sdata.table(path)
        assert (str(error.value) == "R read it") == reads
        if not reads:
            assert f"Your R is version {text}, which is too old" in str(error.value)
    assert sum("getRversion" in code for code in asked) == 1  # asked once a session, not once a file


def test_a_folder_leaves_rds_files_out(tmp_path, monkeypatch):
    from simplydata.data import from_r

    def read_rds(path, label):
        raise AssertionError("a folder must not read its .rds files")

    monkeypatch.setattr(from_r, "read_rds", read_rds)
    folder = tmp_path / "data"
    folder.mkdir()
    (folder / "site_1.csv").write_text("site,count\nN1,3\n", encoding="utf-8")
    (folder / "old.rds").write_bytes(b"not read")
    got = sdata.table(folder).as_pandas()
    assert got["count"].tolist() == [3]
    only = tmp_path / "only_rds"
    only.mkdir()
    (only / "old.rds").write_bytes(b"not read")
    with pytest.raises(SimplydataError) as error:
        sdata.table(only)
    assert "An .rds file is read on its own, with R" in str(error.value)


# ---------------------------------------------------------------- final check (2026-12-30)
def _same(path, **options):
    """The table on both engines, which must be equal; gives the pandas one."""
    slow, fast = (sdata.table(path, fast=f, **options).as_pandas() for f in (False, True))
    pd.testing.assert_frame_equal(slow, fast, check_dtype=False)
    return slow


def test_the_fast_engine_reads_the_same_table(tmp_path):  # B9
    file = tmp_path / "late.csv"
    file.write_text("v,z\n" + "1,1\n" * 10050 + "2.5,1\n")
    assert _same(file)["v"].iloc[-1] == 2.5
    file.write_text("v,z\n" + "1,1\n" * 10050 + "low,1\n")
    assert _same(file)["v"].iloc[-1] == "low"
    file.write_text("id,dose\n1,1.5\n2,NA\n3,2.5\n")
    assert _same(file)["dose"].mean() == 2.0


def test_a_big_file_changes_no_answer(tmp_path, monkeypatch):  # B9
    file = tmp_path / "na.csv"
    file.write_text("id,dose\n1,1.5\n2,NA\n3,2.5\n")
    monkeypatch.setattr("simplydata._data.BIG_FILE_BYTES", 1)
    assert sdata.table(file).find_average_of("dose") == 2.0


@pytest.mark.parametrize("fast", [False, True])
def test_group_files_come_back_with_their_kinds(tmp_path, fast, capsys):  # S3
    table = sdata.table({"site": ["A", "A", "B"], "code": ["007", "010", "1"], "v": [1.5, 2.0, None]}, fast=fast)
    table.save(tmp_path / "by" / "s.csv", one_file_for_each="site")
    assert "007 may come back as the number 7" in " ".join(capsys.readouterr().out.split())
    back = sdata.table(tmp_path / "by", fast=fast)
    assert back.as_pandas()["v"].dropna().tolist() == [1.5, 2.0]


@pytest.mark.parametrize("fast", [False, True])
def test_a_folder_column_kept_as_text_keeps_its_zeros(tmp_path, fast):  # S4
    (tmp_path / "a.csv").write_text("id,v\n007,1\n008,\n")
    (tmp_path / "b.csv").write_text("id,v\nA1,x\nA2,y\n")
    table = sdata.table(tmp_path, fast=fast)
    assert table.get_column("id") == ["007", "008", "A1", "A2"]
    assert table.get_column("v")[0] == "1"


@pytest.mark.parametrize("text", ["", "\n\n\n"])
@pytest.mark.parametrize("fast", [False, True])
def test_an_empty_file_is_said(tmp_path, text, fast):  # S13
    (tmp_path / "b.csv").write_text(text)
    with pytest.raises(SimplydataError, match='"b.csv" is empty'):
        sdata.table(tmp_path / "b.csv", fast=fast)
    (tmp_path / "a.csv").write_text("id\n1\n")
    with pytest.raises(SimplydataError, match='"b.csv" is empty'):
        sdata.table(tmp_path, fast=fast)


@pytest.mark.parametrize("fast", [False, True])
@pytest.mark.parametrize("encoding, text", [("utf-16", "Åse"), ("cp1252", "“x” €")])
def test_the_encoding_advised_reads_the_file(tmp_path, encoding, text, fast):  # S15, S13
    file = tmp_path / "old.csv"
    file.write_bytes(f"name,n\n{text},1\n".encode(encoding))
    with pytest.raises(SimplydataError, match=f'encoding="{encoding}"'):
        sdata.table(file, fast=fast)
    assert sdata.table(file, encoding=encoding, fast=fast).get_column("name") == [text]


def test_long_ids_next_to_an_empty_cell_are_said(tmp_path, capsys):  # S7
    file = tmp_path / "ids.csv"
    file.write_text("id,x\n123456789012345678,1\n123456789012345679,2\n,3\n")
    sdata.table(file)
    assert 'read_as_text=["id"]' in capsys.readouterr().out
    assert sdata.table(file, read_as_text=["id"]).get_column("id")[1] == "123456789012345679"
    assert sdata.table(file, fast=True)._frame["id"].to_list()[1] == 123456789012345679


def test_repeated_and_missing_names_are_the_same_on_both_engines(tmp_path):  # SMALL 2
    file = tmp_path / "twice.csv"
    file.write_text("a,a,,b,a\n1,2,3,4,5\n")
    assert list(_same(file).columns) == list(pd.read_csv(file).columns)


def test_the_separator_guess_is_said_once(tmp_path, capsys):  # SMALL 5
    file = tmp_path / "one.csv"
    file.write_text("a\n1\n\n2\n")
    sdata.table(file, fast=True)
    said = [line for line in capsys.readouterr().out.splitlines() if "guess" in line]
    assert len(said) <= 1
