"""Families for 100 %, batch 31 (approved by Manish 2026-11-28, T1-T15): pandas and Polars text, dates, files and JSON.

Each word, option and value is checked against pandas and Polars themselves, on both table engines (fast=True is a
Polars table), and both engines must give ONE answer. Files are written only inside pytest's tmp_path."""

from __future__ import annotations

import datetime as dt
import io
import json
import warnings

import numpy as np
import pandas as pd
import polars as pl
import pytest

import simplydata as sdata

ENGINES = [False, True]  # pandas, then Polars (fast=True)


def _empty_as_none(values):
    return [None if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA else v for v in values]


# ---------------------------------------------------------------- T1 fill_text_to_length_in
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("at, side", [("end", "right"), ("start", "left"), ("both ends", "both")])
def test_fill_text_to_length_in_matches_pandas_pad_and_polars_pad(fast, at, side, capsys):
    df = pd.DataFrame({"code": ["7", "ab", None, "toolong!!", "é"]})
    table = sdata.table(df, fast=fast).fill_text_to_length_in("code", to_length=5, at=at, with_character="-")
    want = _empty_as_none(df["code"].str.pad(5, side=side, fillchar="-").tolist())
    assert table.get_column("code") == want
    if at != "both ends":
        polars = pl.from_pandas(df)["code"]
        polars = polars.str.pad_end(5, "-") if at == "end" else polars.str.pad_start(5, "-")
        assert table.get_column("code") == polars.to_list()
    assert "3 values changed (longer text is never cut)" in capsys.readouterr().out
    table.undo()
    assert table.get_column("code")[0] == "7"


@pytest.mark.parametrize("fast", ENGINES)
def test_fill_text_to_length_in_defaults_and_plain_errors(fast):
    table = sdata.table(pd.DataFrame({"code": ["a", "bcd"], "n": [1, 2]}), fast=fast)
    assert table.fill_text_to_length_in("code", to_length=3).get_column("code") == ["a  ", "bcd"]
    with pytest.raises(sdata.SimplydataError, match="one character"):
        table.fill_text_to_length_in("code", to_length=3, with_character="--")
    with pytest.raises(sdata.SimplydataError, match="whole"):
        table.fill_text_to_length_in("code", to_length=0)
    with pytest.raises(sdata.SimplydataError, match="turn_into_text"):
        table.fill_text_to_length_in("n", to_length=3)
    with pytest.raises(sdata.SimplydataError, match="at="):
        table.fill_text_to_length_in("code", to_length=3, at="middle")


# ---------------------------------------------------------------- T2 turn_into_sentence_case
@pytest.mark.parametrize("fast", ENGINES)
def test_turn_into_sentence_case_matches_pandas_capitalize(fast, capsys):
    df = pd.DataFrame({"comment": ["the BIG fjord", "2nd TRY", None, "ÉCOLE de MER", " lead space"]})
    table = sdata.table(df, fast=fast).turn_into_sentence_case("comment")
    assert table.get_column("comment") == _empty_as_none(df["comment"].str.capitalize().tolist())
    assert table.get_column("comment")[:2] == ["The big fjord", "2nd try"]
    assert '"the BIG fjord" became "The big fjord"' in capsys.readouterr().out


def test_sentence_case_is_not_title_case():
    table = sdata.table(pd.DataFrame({"t": ["two words"]}))
    assert table.turn_into_sentence_case("t").get_column("t") == ["Two words"]
    assert sdata.table(pd.DataFrame({"t": ["two words"]})).turn_into_title_case("t").get_column("t") == ["Two Words"]


# ---------------------------------------------------------------- T3 turn_into_standard_characters
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("form", ["NFC", "NFD", "NFKC", "NFKD"])
def test_turn_into_standard_characters_matches_pandas_and_polars_normalize(fast, form):
    joined, apart = "café", "café"
    df = pd.DataFrame({"name": [joined, apart, None, "ﬁsh ²"]})
    table = sdata.table(df, fast=fast).turn_into_standard_characters("name", form=form)
    assert table.get_column("name") == _empty_as_none(df["name"].str.normalize(form).tolist())
    assert table.get_column("name") == pl.from_pandas(df)["name"].str.normalize(form).to_list()


@pytest.mark.parametrize("fast", ENGINES)
def test_standard_characters_make_two_spellings_match(fast, capsys):
    table = sdata.table(pd.DataFrame({"name": ["café", "café"]}), fast=fast)
    assert table.count_different_values_in("name") == 2
    table.turn_into_standard_characters("name")
    assert table.count_different_values_in("name") == 1
    assert "1 value changed" in capsys.readouterr().out
    with pytest.raises(sdata.SimplydataError, match="form="):
        table.turn_into_standard_characters("name", form="NFX")


# ---------------------------------------------------------------- T4 split_column(written_as="json") and records
@pytest.mark.parametrize("fast", ENGINES)
def test_split_column_json_matches_polars_json_decode_unnest(fast, capsys):
    raw = ['{"site": {"name": "N1", "depth": 12}, "genes": ["blaTEM", "sul1"], "ok": true}',
           None, '{"site": {"name": "N2"}, "ok": false}']
    df = pd.DataFrame({"id": [1, 2, 3], "raw": raw, "after": ["x", "y", "z"]})
    table = sdata.table(df, fast=fast).split_column("raw", written_as="json")
    assert table.get_column_names() == ["id", "site.name", "site.depth", "genes", "ok", "after"]
    decoded = pl.Series(raw).str.json_decode(infer_schema_length=None)
    assert table.get_column("site.name") == decoded.struct.field("site").struct.field("name").to_list()
    assert table.get_column("site.depth").as_numpy().tolist()[0] == 12
    assert table.get_column("genes") == ["blaTEM;sul1", None, None]
    assert table.get_column("ok") == [True, None, False]
    # pandas json_normalize names the same columns
    normalized = pd.json_normalize([json.loads(r) for r in raw if r is not None])
    assert set(normalized.columns) == {"site.name", "site.depth", "genes", "ok"}
    assert 'Split the JSON text in "raw" into one column for each field' in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_split_column_on_a_record_column(fast, tmp_path):
    frame = pl.DataFrame({"site": [{"name": "N1", "depth": 3}, {"name": "N2", "depth": None}], "v": [1, 2]})
    frame.write_parquet(tmp_path / "records.parquet")
    table = sdata.table(tmp_path / "records.parquet", fast=fast).split_column("site")
    assert table.get_column_names() == ["name", "depth", "v"]
    assert table.get_column("name") == frame.unnest("site")["name"].to_list()


@pytest.mark.parametrize("fast", ENGINES)
def test_split_column_json_plain_errors(fast):
    table = sdata.table(pd.DataFrame({"raw": ['{"a": 1}', "not json"], "a": [1, 2]}), fast=fast)
    with pytest.raises(sdata.SimplydataError, match="Row 2"):
        table.split_column("raw", written_as="json")
    other = sdata.table(pd.DataFrame({"raw": ['{"a": 1}'], "a": [1]}), fast=fast)
    with pytest.raises(sdata.SimplydataError, match="already has a column called a"):
        other.split_column("raw", written_as="json")
    with pytest.raises(sdata.SimplydataError, match="written_as="):
        other.split_column("raw", written_as="yaml")
    with pytest.raises(sdata.SimplydataError, match="record in"):
        sdata.table(pd.DataFrame({"raw": ["[1, 2]"]}), fast=fast).split_column("raw", written_as="json")


# ---------------------------------------------------------------- T5 from_json_path=
@pytest.mark.parametrize("fast", ENGINES)
def test_from_json_path_matches_polars_json_path_match(fast, capsys):
    raw = ['{"site": {"name": "N1"}}', '{"x": 1}', None, '{"site": {"name": "N3", "depth": 4}}']
    table = sdata.table(pd.DataFrame({"raw": raw}), fast=fast)
    table.add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name")
    assert table.get_column("site") == pl.Series(raw).str.json_path_match("$.site.name").to_list()
    assert table.get_column("site") == ["N1", None, None, "N3"]
    assert "1 cell has no such value" in capsys.readouterr().out
    table.add_column_with_part_of_text("depth", from_column="raw", from_json_path="$.site.depth")
    assert table.get_column("depth") == [None, None, None, "4"]


# ---------------------------------------------------------------- T6 change_part_of_date_in
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("part, to", [("year", 2026), ("month", 2), ("day", 1), ("hour", 7), ("minute", 5),
                                      ("second", 9), ("microsecond", 250)])
def test_change_part_of_date_in_matches_polars_dt_replace(fast, part, to):
    times = [dt.datetime(2025, 3, 14, 10, 30, 15), None, dt.datetime(2024, 1, 28, 23, 59, 59)]
    df = pd.DataFrame({"t": pd.Series(times, dtype="datetime64[us]")})
    table = sdata.table(df, fast=fast).change_part_of_date_in("t", part=part, to=to)
    want = pl.from_pandas(df).select(pl.col("t").dt.replace(**{part: to}))["t"].to_list()
    assert _empty_as_none([None if pd.isna(v) else pd.Timestamp(v).to_pydatetime()
                           for v in table.get_column("t")]) == want


@pytest.mark.parametrize("fast", ENGINES)
def test_change_part_of_date_in_plain_errors_and_zones(fast):
    table = sdata.table(pd.DataFrame({"d": pd.to_datetime(["2024-01-31", "2024-03-01"]).date}), fast=fast)
    table.turn_into_dates("d")
    with pytest.raises(sdata.SimplydataError, match="does not exist"):
        table.change_part_of_date_in("d", part="month", to=2)
    days = sdata.table(pl.DataFrame({"d": [dt.date(2024, 1, 31)]}))  # dates without a time of day
    with pytest.raises(sdata.SimplydataError, match="no hours"):
        days.change_part_of_date_in("d", part="hour", to=3)
    assert days.change_part_of_date_in("d", part="day", to=1).get_column("d")[0] == dt.date(2024, 1, 1)
    with pytest.raises(sdata.SimplydataError, match="from 1 to 12"):
        table.change_part_of_date_in("d", part="month", to=13)
    zoned = pd.DataFrame({"t": pd.to_datetime(["2024-07-01 10:00"]).tz_localize("Europe/Oslo")})
    out = sdata.table(zoned, fast=fast).change_part_of_date_in("t", part="hour", to=8)
    assert str(out.get_column("t")[0]).startswith("2024-07-01 08:00:00")


# ---------------------------------------------------------------- T7 parts of a second
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("part", ["millisecond", "microsecond", "nanosecond"])
def test_parts_of_a_second_match_polars(fast, part):
    df = pd.DataFrame({"time": pd.to_datetime(["2026-01-01 00:00:01.123456789", "2026-01-01 00:00:02.5", None])})
    table = sdata.table(df, fast=fast).add_column_with_part_of_date("p", from_column="time", part=part)
    want = getattr(pl.from_pandas(df)["time"].dt, part)().to_list()
    got = [None if pd.isna(v) else int(v) for v in table.get_column("p").as_numpy().tolist()]
    assert got == want


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("unit", ["milliseconds", "microseconds", "nanoseconds"])
def test_counted_in_parts_of_a_second_match_polars_total(fast, unit):
    df = pd.DataFrame({"start": pd.to_datetime(["2026-01-01 00:00:00", "2026-01-01 00:00:05.000250"],
                                               format="ISO8601"),
                       "end": pd.to_datetime(["2026-01-01 00:00:01.5", "2026-01-01 00:00:00"], format="ISO8601")})
    table = sdata.table(df, fast=fast).add_column("gap", by_subtracting=["end", "start"], counted_in=unit)
    frame = pl.from_pandas(df)
    want = getattr((frame["end"] - frame["start"]).dt, "total_" + unit)().to_list()
    assert table.get_column("gap").as_numpy().tolist() == want


# ---------------------------------------------------------------- T8 file endings
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("ending", ["avro", "orc"])
def test_avro_and_orc_save_and_read_back(fast, ending, tmp_path):
    df = pd.DataFrame({"site": ["N1", "N2", None], "depth": [1.5, 2.0, np.nan], "n": [1, 2, 3]})
    path = tmp_path / f"out.{ending}"
    sdata.table(df, fast=fast).save(path)
    back = sdata.table(path, fast=fast)
    parent = pl.read_avro(path).to_pandas() if ending == "avro" else pd.read_orc(path)
    assert back.get_column_names() == list(parent.columns) == ["site", "depth", "n"]
    assert back.get_column("site") == _empty_as_none(parent["site"].tolist())
    assert back.get_column("n").as_numpy().tolist() == [1, 2, 3]


@pytest.mark.parametrize("fast", ENGINES)
def test_xml_save_matches_pandas_to_xml(fast, tmp_path):
    df = pd.DataFrame({"site": ["N1", "N2"], "depth": [1.5, 2.0]})
    sdata.table(df, fast=fast).save(tmp_path / "out.xml")
    df.to_xml(tmp_path / "pandas.xml", index=False, parser="etree")
    assert (tmp_path / "out.xml").read_text(encoding="utf-8") == (tmp_path / "pandas.xml").read_text(encoding="utf-8")
    assert sdata.table(tmp_path / "out.xml").get_column("site") == ["N1", "N2"]


# ---------------------------------------------------------------- T9 one_row_per_line=
@pytest.mark.parametrize("fast", ENGINES)
def test_one_row_per_line_matches_polars_read_lines(fast, tmp_path, capsys):
    path = tmp_path / "run.log"
    path.write_text(">seq1\nACGT\n\nlast line, with a comma\n", encoding="utf-8")
    table = sdata.table(path, one_row_per_line=True, fast=fast)
    assert table.get_column_names() == ["line"]
    assert table.get_column("line") == pl.read_lines(path)["line"].to_list()
    assert table._engine == ("Polars" if fast else "pandas")
    assert "4 rows" in capsys.readouterr().out
    with pytest.raises(sdata.SimplydataError, match="no other reading options"):
        sdata.table(path, one_row_per_line=True, separator=",")
    with pytest.raises(sdata.SimplydataError, match="True or False"):
        sdata.table(path, one_row_per_line="yes")


# ---------------------------------------------------------------- T10 is_a_finite_number() and T15 if ... else
@pytest.mark.parametrize("fast", ENGINES)
def test_is_a_finite_number_matches_polars_is_finite(fast):
    df = pd.DataFrame({"marks": [1.0, np.inf, -np.inf, np.nan, 0.0]})
    table = sdata.table(df, fast=fast).add_column("usable", "is_a_finite_number(marks)")
    want = pl.from_pandas(df)["marks"].is_finite().fill_null(False).to_list()
    assert table.get_column("usable") == want == [True, False, False, False, True]
    assert np.isfinite(df["marks"]).tolist() == want


@pytest.mark.parametrize("fast", ENGINES)
def test_if_else_in_a_formula_matches_polars_zip_with(fast):
    df = pd.DataFrame({"marks": [40.0, 55.0, 30.0, 70.0], "resit": [60.0, 50.0, 45.0, 10.0],
                       "took_resit": [True, False, True, False]})
    table = sdata.table(df, fast=fast).add_column("final", "resit if took_resit else marks")
    frame = pl.from_pandas(df)
    want = frame["resit"].zip_with(frame["took_resit"], frame["marks"]).to_list()
    assert table.get_column("final").as_numpy().tolist() == want == [60.0, 55.0, 45.0, 70.0]
    finite = sdata.table(pd.DataFrame({"a": [1.0, np.inf], "b": [9.0, 9.0]}), fast=fast)
    finite.add_column("safe", "a if is_a_finite_number(a) else b")
    assert finite.get_column("safe").as_numpy().tolist() == [1.0, 9.0]


@pytest.mark.parametrize("fast", ENGINES)
def test_if_else_plain_errors(fast):
    table = sdata.table(pd.DataFrame({"a": [1.0, 2.0], "b": [3.0, 4.0]}), fast=fast)
    with pytest.raises(sdata.SimplydataError, match="yes or no values"):
        table.add_column("c", "a if b else a")
    with pytest.raises(sdata.SimplydataError, match="yes or no"):
        table.add_column("c", "a if a > 1 else b")
    with pytest.raises(sdata.SimplydataError, match="is_a_finite_number"):
        table.add_column("c", "is_finite(a)")


# ---------------------------------------------------------------- T11 colour_scale_on=
@pytest.mark.parametrize("fast", ENGINES)
def test_colour_scale_on_matches_pandas_background_gradient(fast, tmp_path):
    pytest.importorskip("jinja2")
    df = pd.DataFrame({"name": ["a", "b", "c"], "marks": [10, 50, 90]})
    sdata.table(df, fast=fast).save(tmp_path / "report.html", colour_scale_on=["marks"])
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    want = df.style.background_gradient(subset=["marks"]).hide(axis="index")._compute()
    colours = [style for (_r, c), style in want.ctx.items() if c == 1]
    for style in colours:
        assert dict(style)["background-color"] in html
    with pytest.raises(sdata.SimplydataError, match="does not hold numbers"):
        sdata.table(df, fast=fast).save(tmp_path / "r2.html", colour_scale_on=["name"])
    with pytest.raises(sdata.SimplydataError, match="save it as .html"):
        sdata.table(df, fast=fast).save(tmp_path / "r.csv", colour_scale_on=["marks"])


# ---------------------------------------------------------------- T12 the other bit counts
@pytest.mark.parametrize("how, polars_name", [("count zeros", "bitwise_count_zeros"),
                                              ("count leading zeros", "bitwise_leading_zeros"),
                                              ("count trailing zeros", "bitwise_trailing_zeros"),
                                              ("count leading ones", "bitwise_leading_ones"),
                                              ("count trailing ones", "bitwise_trailing_ones")])
def test_bit_counts_match_polars(how, polars_name):
    values = [8, 12, 255, -1, 0, 7]
    got = sdata.number_list(values).work_on_bits(how).as_numpy().tolist()
    assert got == getattr(pl.Series(values, dtype=pl.Int64), polars_name)().to_list()
    assert sdata.number_list(values).work_on_bits(polars_name).as_numpy().tolist() == got
    grid = sdata.number_grid([[8, 12], [255, 1]]).work_on_bits(how).as_numpy()
    assert grid.shape == (2, 2)


def test_trailing_zeros_of_eight():
    assert sdata.number_list([8]).work_on_bits("count trailing zeros").as_numpy().tolist() == [3]


# ---------------------------------------------------------------- T13 a table as a grid
@pytest.mark.parametrize("fast", ENGINES)
def test_number_grid_of_a_table_matches_pandas_dot(fast):
    df = pd.DataFrame({"a": [1.0, 2.0], "b": [3.0, 4.0]})
    other = pd.DataFrame({"x": [1.0, 0.5], "y": [2.0, 1.0]}, index=["a", "b"])
    grid = sdata.number_grid(sdata.table(df, fast=fast))
    product = grid.multiply_as_matrix_by(sdata.number_grid(other.reset_index(drop=True)))
    np.testing.assert_allclose(product.as_numpy(), df.dot(other).to_numpy())
    polars = pl.from_pandas(df)
    np.testing.assert_allclose(sdata.number_grid(polars).as_numpy()[:, 0] @ polars["b"].to_numpy(),
                               polars["a"].dot(polars["b"]))
    with pytest.raises(sdata.SimplydataError, match="numbers only"):
        sdata.number_grid(sdata.table(pd.DataFrame({"a": [1], "t": ["x"]}), fast=fast))


# ---------------------------------------------------------------- T14 one_file_for_each=
@pytest.mark.parametrize("fast", ENGINES)
def test_one_file_for_each_matches_polars_partition_by(fast, tmp_path, capsys):
    df = pd.DataFrame({"site": ["N1", "N2", "N1", "a/../b"], "v": [1, 2, 3, 4]})
    sdata.table(df, fast=fast).save(tmp_path / "by_site", one_file_for_each="site")
    pl.from_pandas(df).write_parquet(tmp_path / "polars", partition_by="site")
    ours = sorted(p.relative_to(tmp_path / "by_site").as_posix() for p in (tmp_path / "by_site").rglob("*.parquet"))
    theirs = sorted(p.relative_to(tmp_path / "polars").as_posix() for p in (tmp_path / "polars").rglob("*.parquet"))
    assert ours == theirs and len(ours) == 3
    assert "Saved 3 Parquet files" in capsys.readouterr().out
    sdata.table(df, fast=fast).save(tmp_path / "csv" / "sales.csv", one_file_for_each="site")
    files = sorted(p.relative_to(tmp_path / "csv").as_posix() for p in (tmp_path / "csv").rglob("*.csv"))
    assert files == ["site=N1/sales.csv", "site=N2/sales.csv", "site=a%2F..%2Fb/sales.csv"]
    assert pl.read_csv(tmp_path / "csv" / "site=N1" / "sales.csv")["v"].to_list() == [1, 3]
    every = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert all(tmp_path in p.parents for p in every)  # nothing outside the folder given


def test_one_file_for_each_refuses_empty_groups(tmp_path):
    df = pd.DataFrame({"site": ["N1", None], "v": [1, 2]})
    with pytest.raises(sdata.SimplydataError, match="empty cell"):
        sdata.table(df).save(tmp_path / "out", one_file_for_each="site")


# ---------------------------------------------------------------- part B: 11 option names renamed (old names work)
def _note(old, new):
    """The note of an other name (owner's decision D1: the earlier names work for good, with no end date)."""
    return f"Note: {old} is {new} in simplydata."


def test_renamed_options_give_the_same_answer_with_a_note(capsys):
    from simplydata._errors import _NOTED

    _NOTED.clear()
    pytest.importorskip("sympy")
    old = sdata.formula("sqrt(2)").show_as_decimal(digits=20)
    assert old == sdata.formula("sqrt(2)").show_as_decimal(how_many_digits=20)
    latex = sdata.formula("x**2 + 2*x + 1").show_as_latex(over_lines=True)
    assert latex == sdata.formula("x**2 + 2*x + 1").show_as_latex(one_term_per_line=True)
    grid = sdata.number_grid([[1, 2], [3, 4]])
    np.testing.assert_array_equal(grid.multiply_as_matrix_by([[0, 1], [1, 0]], from_the_left=True).as_numpy(),
                                  sdata.number_grid([[1, 2], [3, 4]]).multiply_as_matrix_by(
                                      [[0, 1], [1, 0]], other_first=True).as_numpy())
    old_filter = sdata.frequency_filter(keep_below=3, analog=True)
    new_filter = sdata.frequency_filter(keep_below=3, continuous_time=True)
    pd.testing.assert_frame_equal(old_filter.find_poles().as_pandas(), new_filter.find_poles().as_pandas())
    found_old = sdata.frequency_filter(keep_below=10, time_step=0.005, find_order_for={"loss_at": 20})
    found_new = sdata.frequency_filter(keep_below=10, time_step=0.005, find_steepness_for={"loss_at": 20})
    pd.testing.assert_frame_equal(found_old.find_poles().as_pandas(), found_new.find_poles().as_pandas())
    curve = sdata.curve_through_points(x=[0, 5, 10, 20], y=[8.1, 7.9, 6.2, 5.0])
    assert curve.show_pieces(basis="bernstein").get_column_names() == \
        curve.show_pieces(written_as="bernstein").get_column_names()
    out = capsys.readouterr().out
    for old_name, new_name in (("digits=", "how_many_digits="), ("over_lines=", "one_term_per_line="),
                               ("from_the_left=", "other_first="), ("analog=", "continuous_time="),
                               ("find_order_for=", "find_steepness_for="), ("basis=", "written_as=")):
        assert out.count(_note(old_name, new_name)) == 1, (old_name, out)
    assert "will stop working" not in out and "is now called" not in out


def test_renamed_chart_and_colour_options(capsys, marks):
    import matplotlib.pyplot as plt
    from simplydata._errors import _NOTED

    _NOTED.clear()
    chart = sdata.chart(marks).draw_dots(x="height", y="marks").use_style("paper", colour_letters="seaborn")
    chart._render()
    plt.close("all")
    sdata.chart(marks).draw_dots(x="height", y="marks").use_style("paper", one_letter_colours="seaborn")._render()
    plt.close("all")
    with pytest.raises(sdata.SimplydataError, match="only once"):
        sdata.pick_colours_with_sliders(brewer_type="diverging", brewer_kind="diverging")
    assert _note("colour_letters=", "one_letter_colours=") in capsys.readouterr().out


@pytest.mark.parametrize("name, old, new, other", [
    ("stable", "skew", "asymmetry", {"stability": 1.5}),
    ("irwin-hall", "terms", "how_many_terms", {}),
    ("boltzmann", "values", "how_many_values", {"rate": 0.5}),
])
def test_renamed_distribution_parameters(name, old, new, other, capsys):
    from simplydata._errors import _NOTED

    _NOTED.clear()
    value = 0.5 if old == "skew" else 4
    before = sdata.distribution(name, **other, **{old: value})
    after = sdata.distribution(name, **other, **{new: value})
    assert before.find_chance_that_value(is_below=1) == pytest.approx(after.find_chance_that_value(is_below=1))
    said = capsys.readouterr().out
    assert _note(f"{old}=", f"{new}=") in said and "will stop working" not in said
    assert new.replace("_", " ") in repr(after) or new in repr(after)


def test_help_for_the_old_options_points_to_the_new_names(capsys):
    for old, new in (("from_the_left=", "other_first="), ("over_lines=", "one_term_per_line="),
                     ("brewer_type=", "brewer_kind="), ("colour_letters=", "one_letter_colours=")):
        sdata.help(old)
        out = capsys.readouterr().out
        assert f'"{old}" is another name for "{new}"' in out and "both names work" in out, out
        assert "stop working" not in out


# ---------------------------------------------------------------- the names batch 31 closes point to their words
BATCH_31_POINTERS = [
    ("str.center", "fill_text_to_length_in"), ("str.ljust", "fill_text_to_length_in"),
    ("str.rjust", "fill_text_to_length_in"), ("str.pad", "fill_text_to_length_in"),
    ("str.pad_end", "fill_text_to_length_in"), ("str.pad_start", "fill_text_to_length_in"),
    ("str.zfill", "add_zeros_in_front_of"), ("np.strings.center", "fill_text_to_length_in"),
    ("np.strings.ljust", "fill_text_to_length_in"), ("str.capitalize", "turn_into_sentence_case"),
    ("str.normalize", "turn_into_standard_characters"), ("unnest", "split_column"),
    ("str.json_decode", "split_column"), ("str.json_path_match", "add_column_with_part_of_text"),
    ("dt.replace", "change_part_of_date_in"), ("dt.millisecond", "add_column_with_part_of_date"),
    ("dt.nanosecond", "add_column_with_part_of_date"), ("dt.total_milliseconds", "add_column"),
    ("read_orc", "table"), ("read_avro", "table"), ("read_lines", "table"), ("to_orc", "save"), ("to_xml", "save"),
    ("write_avro", "save"), ("is_finite", "add_column"), ("is_infinite", "add_column"),
    ("bitwise_count_zeros", "work_on_bits"), ("bitwise_trailing_ones", "work_on_bits"), ("zip_with", "add_column"),
    ("dot", "number_grid"), ("PartitionBy", "save"),
    # part C (owner's decision D2)
    ("str.swapcase", "turn_into_swapped_case"), ("np.strings.swapcase", "turn_into_swapped_case"),
    ("str.reverse", "turn_into_backwards_text"), ("str.repeat", "repeat_text_in"),
    ("np.strings.multiply", "repeat_text_in"), ("str.wrap", "break_text_into_lines_in"),
    ("pl.DataFrame.clear", "keep_first_rows"),
]


@pytest.mark.parametrize("typed, word", BATCH_31_POINTERS)
def test_every_name_batch_31_closes_points_to_its_word(typed, word, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert f'sdata.help("{word}")' in out.splitlines()[-1], (typed, out)
    assert "as_pandas()" not in out.splitlines()[-1] or word in out.splitlines()[-1]


def test_a_table_style_names_colour_scale_on():
    from simplydata._errors import MissingWordError

    with pytest.raises(MissingWordError) as info:
        sdata.table(sdata.get_example("marks")).style  # noqa: B018 - the pointer is the point
    assert "colour_scale_on=" in str(info.value)


# ---------------------------------------------------------------- part C (owner's decision D2): four text words
@pytest.mark.parametrize("fast", ENGINES)
def test_turn_into_swapped_case_matches_pandas_swapcase(fast, capsys):
    df = pd.DataFrame({"name": ["aBc", "Ölja 2", None, "ABC"]})
    table = sdata.table(df, fast=fast).turn_into_swapped_case("name")
    assert table.get_column("name") == _empty_as_none(df["name"].str.swapcase().tolist()) == ["AbC", "öLJA 2", None,
                                                                                            "abc"]
    assert '"aBc" became "AbC"' in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_turn_into_backwards_text_matches_polars_reverse(fast):
    df = pd.DataFrame({"seq": ["ACGT", "é1", None, ""]})
    table = sdata.table(df, fast=fast).turn_into_backwards_text("seq")
    assert table.get_column("seq") == pl.from_pandas(df)["seq"].str.reverse().to_list()
    assert table.get_column("seq")[0] == "TGCA"
    assert table.get_column("seq")[:3] == _empty_as_none([v[::-1] if isinstance(v, str) else v for v in df["seq"]])[:3]


@pytest.mark.parametrize("fast", ENGINES)
def test_repeat_text_in_matches_pandas_repeat(fast):
    df = pd.DataFrame({"code": ["ab", None, "x"]})
    for n in (0, 1, 3):
        table = sdata.table(df, fast=fast).repeat_text_in("code", how_many_times=n)
        assert table.get_column("code") == _empty_as_none(df["code"].str.repeat(n).tolist())
    with pytest.raises(sdata.SimplydataError, match="whole number of 0 or more"):
        sdata.table(df, fast=fast).repeat_text_in("code", how_many_times=-1)
    with pytest.raises(sdata.SimplydataError, match="whole number of 0 or more"):
        sdata.table(df, fast=fast).repeat_text_in("code", how_many_times=1.5)


@pytest.mark.parametrize("fast", ENGINES)
def test_break_text_into_lines_in_matches_pandas_wrap(fast):
    df = pd.DataFrame({"note": ["the quick brown fox jumps over", None, "short", "averyveryverylongword here"]})
    table = sdata.table(df, fast=fast).break_text_into_lines_in("note", line_length=10)
    assert table.get_column("note") == _empty_as_none(df["note"].str.wrap(10).tolist())
    assert all(len(line) <= 10 for v in table.get_column("note") if v for line in v.split("\n"))
    with pytest.raises(sdata.SimplydataError, match="line_length="):
        sdata.table(df, fast=fast).break_text_into_lines_in("note", line_length=0)


def test_clear_points_to_keep_first_rows_zero(capsys, marks):
    sdata.help("pl.DataFrame.clear")
    assert "keep_first_rows(0)" in capsys.readouterr().out
    table = sdata.table(marks).keep_first_rows(0)
    assert table.count_rows() == 0 and table.get_column_names() == list(marks.columns)


# ---------------------------------------------------------------- owner's decision D3: HDF5 and .ods ([files])
@pytest.mark.parametrize("fast", ENGINES)
def test_hdf5_save_and_read_back_by_table_name(fast, tmp_path):
    pytest.importorskip("tables")
    df = pd.DataFrame({"site": ["N1", None, "S1"], "depth": [1.5, np.nan, 3.0], "n": [1, 2, 3]})
    path = tmp_path / "store.h5"
    sdata.table(df, fast=fast).save(path, in_table="samples")
    sdata.table(df.head(1), fast=fast).save(path, in_table="first")
    back = sdata.table(path, in_table="samples", fast=fast)
    parent = pd.read_hdf(path, key="samples")
    assert back.get_column("site") == _empty_as_none(parent["site"].tolist()) == ["N1", None, "S1"]
    assert back.get_column("n").as_numpy().tolist() == [1, 2, 3]
    with pytest.raises(sdata.SimplydataError, match="holds 2 tables"):
        sdata.table(path)
    with pytest.raises(sdata.SimplydataError, match='no table called "other"'):
        sdata.table(path, in_table="other")


def test_hdf5_and_ods_without_their_package_say_how_to_install(tmp_path, monkeypatch):
    import builtins

    real = builtins.__import__

    def blocked(name, *args, **kwargs):
        if name in ("tables", "fastexcel"):
            raise ImportError(name)
        return real(name, *args, **kwargs)

    (tmp_path / "x.h5").write_bytes(b"not hdf5")
    (tmp_path / "x.ods").write_bytes(b"not ods")
    monkeypatch.setattr(builtins, "__import__", blocked)
    for name in ("x.h5", "x.ods"):
        with pytest.raises(sdata.SimplydataError, match=r'pip install "simplydata\[files\]"'):
            sdata.table(tmp_path / name)
    with pytest.raises(sdata.SimplydataError, match=r'pip install "simplydata\[files\]"'):
        sdata.table(pd.DataFrame({"a": [1]})).save(tmp_path / "y.h5")


@pytest.mark.parametrize("fast", ENGINES)
def test_ods_is_read_by_polars_read_ods(fast, tmp_path):
    pytest.importorskip("fastexcel")
    pytest.importorskip("odf", reason="odfpy writes the test file (pandas to_excel(engine='odf'))")
    df = pd.DataFrame({"site": ["N1", "S1"], "depth": [1.5, 3.0]})
    df.to_excel(tmp_path / "sheet.ods", index=False, engine="odf")
    table = sdata.table(tmp_path / "sheet.ods", fast=fast)
    parent = pl.read_ods(tmp_path / "sheet.ods")
    assert table.get_column("site") == parent["site"].to_list()
    assert table.get_column("depth").as_numpy().tolist() == parent["depth"].to_list()


# ---------------------------------------------------------------- the review of batch 31
def test_one_file_for_each_refuses_folder_names_one_computer_counts_as_the_same(tmp_path):
    df = pd.DataFrame({"site": ["N1", "n1", "N2"], "v": [1, 2, 3]})
    for target in (tmp_path / "parquet", tmp_path / "csv" / "s.csv"):
        with pytest.raises(sdata.SimplydataError, match="count as the same name"):
            sdata.table(df).save(target, one_file_for_each="site")
    assert not any(p.is_file() for p in tmp_path.rglob("*"))  # nothing written


def test_one_file_for_each_writes_trailing_dots_spaces_and_device_names_safely(tmp_path):
    df = pd.DataFrame({"site": ["N1", "N1.", "N1 ", "CON", "a\\b", ".."], "v": [1, 2, 3, 4, 5, 6]})
    sdata.table(df).save(tmp_path / "out", one_file_for_each="site")
    names = sorted(p.parent.name for p in (tmp_path / "out").rglob("*.parquet"))
    assert len(names) == 6 and len({n.casefold() for n in names}) == 6
    assert all(not n.endswith((".", " ")) for n in names)
    back = sdata.table(tmp_path / "out")
    assert sorted(back.get_column("site")) == sorted(df["site"])  # every group read back, none lost
    assert all(tmp_path / "out" in p.parents for p in tmp_path.rglob("*.parquet"))


def test_one_file_for_each_refuses_a_folder_that_is_not_empty_or_a_file(tmp_path):
    df = pd.DataFrame({"site": ["N1", "N2"], "v": [1, 2]})
    sdata.table(df).save(tmp_path / "out", one_file_for_each="site")
    with pytest.raises(sdata.SimplydataError, match="is not empty"):
        sdata.table(df.head(1)).save(tmp_path / "out", one_file_for_each="site")
    (tmp_path / "afile").write_text("x")
    with pytest.raises(sdata.SimplydataError, match="is a file"):
        sdata.table(df).save(tmp_path / "afile", one_file_for_each="site")


@pytest.mark.parametrize("fast", ENGINES)
def test_a_folder_of_group_files_reads_back(fast, tmp_path):
    df = pd.DataFrame({"site": ["N1", "N2", "N1"], "v": [1, 2, 3]})
    sdata.table(df, fast=fast).save(tmp_path / "pq", one_file_for_each="site")
    sdata.table(df, fast=fast).save(tmp_path / "cs" / "s.csv", one_file_for_each="site")
    for folder in ("pq", "cs"):
        back = sdata.table(tmp_path / folder, fast=fast)
        assert back.count_rows() == 3 and sorted(back.get_column("v").as_numpy().tolist()) == [1, 2, 3]


def test_orc_with_dates_never_leaves_a_half_file(tmp_path):
    df = pd.DataFrame({"t": pd.to_datetime(["2024-01-01 10:00", None]), "n": [1, 2]})
    path = tmp_path / "d.orc"
    try:
        sdata.table(df).save(path)
    except sdata.SimplydataError as error:
        assert "could not be saved as ORC" in str(error)
        assert not path.exists()
    else:
        back = sdata.table(path)
        assert back.count_rows() == 2 and str(back.get_column("t")[0]).startswith("2024-01-01 10:00")


@pytest.mark.parametrize("fast", ENGINES)
def test_colour_scale_page_writes_cells_and_names_as_text(fast, tmp_path):
    pytest.importorskip("jinja2")
    import warnings

    df = pd.DataFrame({"<b>name</b>": ["<script>alert(1)</script>", None], "marks": [1.0, None],
                       "m": [1.0, np.inf]})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        sdata.table(df, fast=fast).save(tmp_path / "c.html", colour_scale_on=["marks", "m"])
    html = (tmp_path / "c.html").read_text(encoding="utf-8")
    assert "<script>" not in html and "&lt;script&gt;" in html and "<b>name</b>" not in html
    assert ">nan<" not in html.lower() and ">none<" not in html.lower()


@pytest.mark.parametrize("fast", ENGINES)
def test_yes_no_column_with_empty_cells_on_both_engines(fast):
    df = pd.DataFrame({"took": pd.Series([True, None, False], dtype=object), "a": [1.0, 2.0, 3.0],
                       "b": [9.0, 8.0, 7.0]})
    table = sdata.table(df, fast=fast).add_column("c", "a if took else b")
    assert _empty_as_none(table.get_column("c").as_numpy().tolist()) == [1.0, None, 7.0]
    grid = sdata.number_grid(sdata.table(df, fast=fast))
    np.testing.assert_array_equal(grid.as_numpy()[:, 0], [1.0, np.nan, 0.0])


def test_a_pandas_record_column_keeps_every_field():
    records = [{"a": 1}] * 150 + [{"a": 2, "late": "x"}, None]
    table = sdata.table(pd.DataFrame({"r": records})).split_column("r")
    assert table.get_column_names() == ["a", "late"]
    assert table.get_column("late")[150] == "x" and table.get_column("late")[151] is None
    with pytest.raises(sdata.SimplydataError, match="numbers in some rows and text"):
        sdata.table(pd.DataFrame({"r": [{"a": 1}, {"a": "x"}]})).split_column("r")


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("raw, said", [
    (['{"a.b": 1, "a": {"b": 2}}'], "would both give"), (['{"a": 1, "a": 2}'], "twice"),
    (['{"a": NaN}'], "not JSON"), (['{"a": 99999999999999999999}'], "too big"), (["{}", "{}"], "every record is empty"),
])
def test_split_column_json_refuses_what_cannot_be_columns(fast, raw, said):
    table = sdata.table(pd.DataFrame({"raw": raw}), fast=fast)
    with pytest.raises(sdata.SimplydataError, match=said):
        table.split_column("raw", written_as="json")
    assert table.get_column_names() == ["raw"]  # the column is kept


def test_split_column_json_refuses_separator():
    with pytest.raises(sdata.SimplydataError, match="separator="):
        sdata.table(pd.DataFrame({"raw": ['{"a": 1}']})).split_column("raw", separator=",", written_as="json")


def test_avro_with_a_time_zone_saves_utc_with_a_note(tmp_path, capsys):
    df = pd.DataFrame({"t": pd.to_datetime(["2024-07-01 10:00"]).tz_localize("Europe/Oslo")})
    sdata.table(df).save(tmp_path / "z.avro")
    assert "UTC" in capsys.readouterr().out
    assert str(pl.read_avro(tmp_path / "z.avro")["t"][0]) == "2024-07-01 08:00:00"


def test_xml_refuses_names_and_control_characters_it_cannot_hold(tmp_path):
    with pytest.raises(sdata.SimplydataError, match="XML needs column names"):
        sdata.table(pd.DataFrame({"my col": [1]})).save(tmp_path / "a.xml")
    with pytest.raises(sdata.SimplydataError, match="control character"):
        sdata.table(pd.DataFrame({"a": ["x\x01y"]})).save(tmp_path / "b.xml")
    assert not list(tmp_path.iterdir())


def test_from_json_path_says_when_text_is_not_json():
    with pytest.raises(sdata.SimplydataError, match="Row 2"):
        sdata.table(pd.DataFrame({"raw": ['{"a": 1}', "not json"]})).add_column_with_part_of_text(
            "a", from_column="raw", from_json_path="a")


def test_change_part_of_date_in_a_summer_time_gap_says_so_and_microseconds_keep_nanoseconds():
    zoned = pd.DataFrame({"t": pd.to_datetime(["2024-03-31 01:30"]).tz_localize("Europe/Oslo")})
    with pytest.raises(sdata.SimplydataError, match="summer time") as info:
        sdata.table(zoned).change_part_of_date_in("t", part="hour", to=2)
    assert "ambiguous=" not in str(info.value) and "non_existent=" not in str(info.value)
    ns = pd.DataFrame({"t": pd.to_datetime(["2026-01-01 00:00:01.123456789"])})
    out = sdata.table(ns).change_part_of_date_in("t", part="microsecond", to=5)
    assert pd.Timestamp(out.get_column("t")[0]).nanosecond == 789


# ---------------------------------------------------------------- final check: a failed save never damages a file (B2)
class _Unwritable:
    """A cell whose text cannot be made: the writer stops in the middle of the file."""

    def __str__(self):
        raise ValueError("no text for this cell")

    __repr__ = __str__


CONTROL = {"n": [1, 2], "b": ["x\x01", "y"]}
MIXED = {"n": [1, 2, 3], "b": ["x", 2, dt.date(2020, 1, 1)]}
NAMED = {"n": [1, 2], "b": [{"k": 1}, {"k": "z"}]}
LENGTHS = {"n": [1, 2], "b": [dt.timedelta(hours=1), None]}
BROKEN = {"n": [1, 2], "b": ["x", _Unwritable()]}
FAILED_SAVES = [
    ("csv", {}, BROKEN), ("tsv", {}, BROKEN), ("csv.gz", {}, BROKEN), ("tsv.gz", {}, BROKEN), ("html", {}, BROKEN),
    ("xlsx", {}, CONTROL), ("xlsx", {"in_sheet": "one"}, CONTROL), ("docx", {}, CONTROL),
    ("feather", {}, MIXED), ("parquet", {}, MIXED), ("dta", {}, MIXED), ("md", {}, MIXED), ("tex", {}, MIXED),
    ("orc", {}, LENGTHS), ("avro", {}, LENGTHS), ("xml", {}, {"n": [1, 2], "b": [[1, 2], [3]]}),
    ("h5", {"in_table": "one"}, MIXED), ("hdf5", {"in_table": "one"}, MIXED),
    ("sqlite", {"in_table": "one"}, NAMED), ("db", {"in_table": "one"}, NAMED),
    ("duckdb", {"in_table": "one"}, {"n": [1, 2], "b": [1 + 2j, 3j]}),
]


@pytest.mark.parametrize("ending, options, bad", FAILED_SAVES)
def test_a_failed_save_leaves_the_old_file_as_it_was(ending, options, bad, tmp_path):
    needed = {"docx": "docx", "h5": "tables", "hdf5": "tables", "orc": "pyarrow.orc", "duckdb": "duckdb",
              "tex": "jinja2"}
    if ending in needed:
        pytest.importorskip(needed[ending])
    file = tmp_path / f"results.{ending}"
    sdata.table({"n": [1, 2, 3], "b": ["x", "y", "z"]}).save(file, **options)
    before = file.read_bytes()
    broken = sdata.table(pd.DataFrame(bad))
    with pytest.raises(sdata.SimplydataError, match="saved|store"):
        broken.save(file, **options)
    assert file.read_bytes() == before
    assert [p.name for p in tmp_path.iterdir()] == [file.name]  # and no unfinished file is left beside it


@pytest.mark.parametrize("ending", ["csv", "json", "jsonl", "parquet", "feather", "xlsx", "md"])
@pytest.mark.parametrize("fast", ENGINES)
def test_a_file_that_cannot_be_replaced_stays_and_nothing_is_left(ending, fast, tmp_path, monkeypatch):
    file = tmp_path / f"results.{ending}"
    sdata.table({"n": [1, 2, 3]}, fast=fast).save(file)
    before = file.read_bytes()

    def open_elsewhere(*_):
        raise PermissionError("in use")

    monkeypatch.setattr("os.replace", open_elsewhere)
    with pytest.raises(PermissionError, match="open in another program") as stopped:
        sdata.table({"n": [4]}, fast=fast).save(file)
    assert isinstance(stopped.value, sdata.SimplydataError)
    assert file.read_bytes() == before
    assert [p.name for p in tmp_path.iterdir()] == [file.name]


def test_a_new_file_that_fails_leaves_nothing(tmp_path):
    for name, options in [("a.xlsx", {}), ("b.feather", {}), ("c.sqlite", {"in_table": "one"})]:
        with pytest.raises(sdata.SimplydataError):
            sdata.table(pd.DataFrame({"b": ["x\x01", {"k": 1}, 2]})).save(tmp_path / name, **options)
    assert not list(tmp_path.iterdir())


def test_a_saved_file_keeps_its_rights_and_a_link_stays_a_link(tmp_path):
    import os

    file = tmp_path / "results.csv"
    sdata.table({"n": [1]}).save(file)
    if os.name != "nt":
        file.chmod(0o600)
    link = tmp_path / "link.csv"
    try:
        link.symlink_to(file)
    except OSError:
        link = file  # Windows makes links only with special rights
    sdata.table({"n": [2]}).save(link)
    assert file.read_text() == "n\n2\n"
    if os.name != "nt":
        assert file.stat().st_mode & 0o777 == 0o600
        assert link.is_symlink()


# ---------------------------------------------------------------- final check: what comes back from a file
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("ending", ["json", "jsonl"])
def test_json_keeps_every_digit_and_the_form_of_the_rest(fast, ending, tmp_path):  # B6
    df = pd.DataFrame({"p": [3.2e-15, 0.1234567890123456, None, 1e300], "n": [1, 2, 3, 4], "s": ["å/b", None, "x", "y"],
                       "d": pd.to_datetime(["2026-01-01", None, "2026-01-02", "2026-01-03"]), "w": [1.0, 2.0, 3.0, 4.0]})
    file = tmp_path / f"p.{ending}"
    sdata.table(df, fast=fast).save(file)
    text = file.read_text(encoding="utf-8")
    rows = json.loads(text) if ending == "json" else [json.loads(line) for line in text.splitlines()]
    how = {"lines": True} if ending == "jsonl" else {}
    assert [r["p"] for r in rows] == [3.2e-15, 0.1234567890123456, None, 1e300]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        old = pd.read_json(io.StringIO(df.drop(columns="p").to_json(orient="records", **how)), **how)
    pd.testing.assert_frame_equal(pd.read_json(io.StringIO(text), **how).drop(columns="p"), old)
    back = sdata.table(file, fast=fast).as_pandas()["p"]
    assert back.dropna().tolist() == [3.2e-15, 0.1234567890123456, 1e300] and back.isna().sum() == 1


def test_json_comes_back_exactly_equal(tmp_path):  # B6
    rng = np.random.default_rng(1)
    x = rng.normal(size=5000) * 10.0 ** rng.integers(-300, 300, 5000)
    sdata.table({"x": x}).save(tmp_path / "x.json")
    assert (sdata.table(tmp_path / "x.json").as_pandas()["x"].to_numpy() == x).all()


@pytest.mark.parametrize("fast", ENGINES)
def test_text_that_becomes_a_formula_in_excel_is_said(fast, tmp_path, capsys):  # B3
    table = sdata.table({"a": ["=1+1", "x", "=not a formula"]}, fast=fast)
    table.save(tmp_path / "f.xlsx")
    assert '2 text cells of "a" begin with "=", such as "=1+1"' in capsys.readouterr().out
    table.save(tmp_path / "g.xlsx", in_sheet="one")
    assert 'begin with "="' in capsys.readouterr().out
    sdata.table({"a": ["x"]}, fast=fast).save(tmp_path / "h.xlsx")
    assert "=" not in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_a_web_page_table_keeps_letters_and_says_shortened_numbers(fast, tmp_path, capsys):  # S10
    df = pd.DataFrame({"n": ["Åse", "अ"], "x": [0.1 + 0.2, 1.0], "y": [0.123456789012, None], "z": [1.5, 1e-9]})
    sdata.table(df, fast=fast).save(tmp_path / "t.html")
    said = capsys.readouterr().out
    assert 'the web page shows the numbers in "x", "y" shortened; a .csv or .parquet file keeps every digit' in said
    text = (tmp_path / "t.html").read_text(encoding="utf-8")
    assert text == f'<meta charset="utf-8">\n{df.to_html(index=False)}\n'  # pandas' own number form
    assert sdata.table(tmp_path / "t.html").get_column("n") == ["Åse", "अ"]
    capsys.readouterr()
    sdata.table({"x": [0.25, None, 1e20], "i": [1, 2, 2**60]}, fast=fast).save(tmp_path / "u.html")
    assert "shortened" not in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("ending", ["json", "jsonl"])
def test_infinite_numbers_that_json_leaves_empty_are_said(fast, ending, tmp_path, capsys):
    df = pd.DataFrame({"p": [float("inf"), -float("inf"), 1.0], "q": [1.5, None, 2.0]})
    table = sdata.table(df, fast=fast)
    table.save(tmp_path / f"p.{ending}")
    said = capsys.readouterr().out
    assert 'Note: "p" holds infinite numbers' in said and '"q"' not in said
    assert sdata.table(tmp_path / f"p.{ending}").as_pandas()["p"].isna().tolist() == [True, True, False]  # as pandas
    for kept in ("csv", "parquet"):  # the two file types the note names
        table.save(tmp_path / f"p.{kept}")
        assert sdata.table(tmp_path / f"p.{kept}", fast=fast).as_pandas()["p"].tolist() == df["p"].tolist()
    capsys.readouterr()
    table.keep_columns("q").save(tmp_path / f"q.{ending}")
    assert "infinite" not in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_a_web_page_shows_infinite_numbers_whole(fast, tmp_path, capsys):
    sdata.table({"p": [float("inf"), -float("inf"), 1.0]}, fast=fast).save(tmp_path / "p.html")
    assert "shortened" not in capsys.readouterr().out


@pytest.mark.parametrize("ending", ["xlsx", "dta"])
def test_digits_and_parts_of_a_second_a_file_cannot_keep_are_said(ending, tmp_path, capsys):  # S7, SMALL 7
    df = pd.DataFrame({"id": [9007199254740993], "t": pd.to_datetime(["2026-01-01 10:00:00.123456"])})
    sdata.table(df).save(tmp_path / f"a.{ending}")
    said = capsys.readouterr().out
    assert '"id" holds whole numbers of more than 15 digits' in said and "thousandth of a second" in said
    df = pd.DataFrame({"id": [12], "t": pd.to_datetime(["2026-01-01 10:00:00.123"])})
    sdata.table(df).save(tmp_path / f"b.{ending}")
    assert "Note" not in capsys.readouterr().out


@pytest.mark.parametrize("ending, words", [("jsonl", "milliseconds"), ("sqlite", "read back as text"),
                                           ("xml", "read back as text"), ("html", "read back as text"),
                                           ("duckdb", "clock")])
def test_what_a_file_does_to_dates_is_said(ending, words, tmp_path, capsys):  # SMALL 3, 4
    if ending == "duckdb":
        pytest.importorskip("duckdb")
    t = pd.to_datetime(["2026-07-01 12:00"])
    df = pd.DataFrame({"d": t.tz_localize("Europe/Oslo") if ending == "duckdb" else t})
    sdata.table(df).save(tmp_path / f"d.{ending}", **({"in_table": "one"} if ending in ("sqlite", "duckdb") else {}))
    assert words in capsys.readouterr().out
