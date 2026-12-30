"""Families for 100 %, batch 31 (approved by Manish 2026-11-28, T1-T15): the table words and options for pandas and
Polars text, dates, files and JSON, each with the same job in pandas and Polars."""

from . import Entry

SAID = "simplydata also says in a sentence what changed, and keeps the table before the step (undo)."
TOLD = "simplydata also says the answer in a sentence."

ENTRIES = [
    # ---------------------------------------------------------------- new table words
    Entry(
        word="table.fill_text_to_length_in",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.fill_text_to_length_in("name", to_length=8, at="end", with_character="-")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # fill_text_to_length_in("name", to_length=8, at="end", with_character="-")
                df.assign(name=df["name"].str.pad(8, side="right", fillchar="-"))     # (1)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                # fill_text_to_length_in("name", to_length=8, at="end", with_character="-")
                df.with_columns(pl.col("name").str.pad_end(8, "-"))                   # (1)
            """,
        },
        compare="table",
        choices=('at="end" by default (the text stays at the left), with a space unless with_character= says '
                 'otherwise; "both ends" is pandas str.pad(side="both") on both engines.',),
        also="a longer text is never cut, and the sentence says how many values changed. " + SAID,
    ),
    Entry(
        word="table.turn_into_sentence_case",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.turn_into_uppercase("name")
            table.turn_into_sentence_case("name")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                df["name"] = df["name"].str.upper()
                # turn_into_sentence_case("name")
                df.assign(name=df["name"].str.capitalize())                          # (1)
            """,
        },
        compare="table",
        choices=("pandas str.capitalize() (Python's str.capitalize) on both engines: Polars has no word for it.",),
        also=SAID,
    ),
    Entry(
        word="table.turn_into_standard_characters",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.turn_into_standard_characters("name")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # turn_into_standard_characters("name")
                df.assign(name=df["name"].str.normalize("NFC"))                       # (1)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                # turn_into_standard_characters("name")
                df.with_columns(pl.col("name").str.normalize("NFC"))                  # (1)
            """,
        },
        compare="table",
        choices=('form="NFC" by default (one character where Unicode has one, the form most systems store); pandas '
                 "str.normalize on both engines.",),
        also="the sentence says how many values changed. " + SAID,
    ),
    Entry(
        word="table.change_part_of_date_in",
        data="shop",
        ours="""
            table = sdata.get_example("shop")
            table.turn_into_dates("date")
            table.change_part_of_date_in("date", part="year", to=2027)
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("shop.csv", parse_dates=["date"])
                # change_part_of_date_in("date", part="year", to=2027)
                df.assign(date=df["date"].map(lambda d: d.replace(year=2027)))        # (1)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("shop.csv", try_parse_dates=True)
                df = df.with_columns(pl.col("date").cast(pl.Datetime("us")))
                # change_part_of_date_in("date", part="year", to=2027)
                df.with_columns(pl.col("date").dt.replace(year=2027))                 # (1)
            """,
        },
        compare="table",
        choices=("Polars dt.replace() on both engines; a date the new part makes impossible (31 April) stops before "
                 "anything changes.",),
        also=SAID,
    ),
    # ---------------------------------------------------------------- new options and values
    Entry(
        word="table.split_column",
        option='written_as="json"',
        ours="""
            table = sdata.table({"id": [1, 2], "raw": ['{"site": "N1", "depth": 12}', '{"site": "N2", "depth": 30}']})
            table.split_column("raw", written_as="json")
        """,
        code={
            "pandas": """
                import json
                import pandas as pd
                df = pd.DataFrame({"id": [1, 2], "raw": ['{"site": "N1", "depth": 12}',
                                                        '{"site": "N2", "depth": 30}']})
                # split_column("raw", written_as="json")
                fields = pd.json_normalize([json.loads(r) for r in df["raw"]])
                pd.concat([df[["id"]], fields], axis=1)
            """,
            "Polars": """
                import polars as pl
                df = pl.DataFrame({"id": [1, 2], "raw": ['{"site": "N1", "depth": 12}',
                                                        '{"site": "N2", "depth": 30}']})
                # split_column("raw", written_as="json")
                decoded = df["raw"].str.json_decode(infer_schema_length=None)         # (1)
                df.with_columns(decoded).unnest("raw")                                # (2)
            """,
        },
        compare="table",
        choices=("the types read from every row (Polars json_decode on both engines).",
                 "the fields take the place of the column; a record inside a record becomes \"site.name\" columns, "
                 "as pandas json_normalize names them.",),
        also="a cell that is not JSON stops with its row number. " + SAID,
    ),
    Entry(
        word="table.add_column_with_part_of_text",
        option="from_json_path=",
        ours="""
            table = sdata.table({"raw": ['{"site": {"name": "N1"}}', '{"site": {"name": "N2"}}', '{"x": 1}']})
            table.add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name")
        """,
        code={
            "Polars": """
                import polars as pl
                df = pl.DataFrame({"raw": ['{"site": {"name": "N1"}}', '{"site": {"name": "N2"}}', '{"x": 1}']})
                # add_column_with_part_of_text("site", from_column="raw", from_json_path="site.name")
                df.with_columns(site=pl.col("raw").str.json_path_match("$.site.name"))  # (1)
            """,
        },
        compare="table",
        choices=("the path without \"$.\" in front is read as from the top of each record; Polars json_path_match on "
                 "both engines, empty where there is no such value.",),
        also=SAID,
    ),
    Entry(
        word="table.add_column_with_part_of_date",
        option='part="millisecond"',
        ours="""
            import datetime as dt
            table = sdata.table({"time": [dt.datetime(2026, 1, 1, 8, 0, 1, 250000),
                                          dt.datetime(2026, 1, 1, 8, 0, 2, 750000)]})
            table.add_column_with_part_of_date("ms", from_column="time", part="millisecond")
        """,
        code={
            "Polars": """
                import datetime as dt
                import polars as pl
                df = pl.DataFrame({"time": [dt.datetime(2026, 1, 1, 8, 0, 1, 250000),
                                            dt.datetime(2026, 1, 1, 8, 0, 2, 750000)]})
                # add_column_with_part_of_date("ms", from_column="time", part="millisecond")
                df.with_columns(ms=pl.col("time").dt.millisecond().cast(pl.Int64))      # (1)
            """,
        },
        compare="table",
        choices=("the part within its second, Polars dt.millisecond() on both engines (pandas dt.nanosecond counts "
                 "only what is left after the microseconds).",),
        also=SAID,
    ),
    Entry(
        word="table.add_column",
        option='counted_in="milliseconds"',
        ours="""
            import datetime as dt
            table = sdata.table({"start": [dt.datetime(2026, 1, 1, 8), dt.datetime(2026, 1, 1, 8, 0, 5, 500000)],
                                 "end": [dt.datetime(2026, 1, 1, 8, 0, 1, 250000), dt.datetime(2026, 1, 1, 8, 0, 4)]})
            table.add_column("gap", by_subtracting=["end", "start"], counted_in="milliseconds")
        """,
        code={
            "Polars": """
                import datetime as dt
                import polars as pl
                df = pl.DataFrame({"start": [dt.datetime(2026, 1, 1, 8), dt.datetime(2026, 1, 1, 8, 0, 5, 500000)],
                                   "end": [dt.datetime(2026, 1, 1, 8, 0, 1, 250000), dt.datetime(2026, 1, 1, 8, 0, 4)]})
                # add_column("gap", by_subtracting=["end", "start"], counted_in="milliseconds")
                df.with_columns(gap=(pl.col("end") - pl.col("start")).dt.total_milliseconds())  # (1)
            """,
        },
        compare="table",
        choices=("whole milliseconds counted towards zero, Polars dt.total_milliseconds() on both engines.",),
        also=SAID,
    ),
    Entry(
        word="table.add_column",
        option="is_a_finite_number()",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.add_column("usable", "is_a_finite_number(marks / (hours - 6.3))")
        """,
        code={
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                # add_column("usable", "is_a_finite_number(marks / (hours - 6.3))")
                ratio = pl.when(pl.col("hours") - 6.3 != 0).then(pl.col("marks") / (pl.col("hours") - 6.3))
                df.with_columns(usable=ratio.is_finite().fill_null(False))           # (1)
            """,
        },
        compare="table",
        choices=("False (never empty) for inf, -inf and an empty cell; dividing by zero gives an empty cell first.",),
        also=SAID,
    ),
    Entry(
        word="table.add_column",
        option='"a if yes_no else b"',
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.add_column("usable", "is_a_finite_number(marks / (hours - 6.3))")
            table.add_column("score", "marks if usable else hours")
        """,
        code={
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                ratio = pl.when(pl.col("hours") - 6.3 != 0).then(pl.col("marks") / (pl.col("hours") - 6.3))
                df = df.with_columns(usable=ratio.is_finite().fill_null(False))
                # add_column("score", "marks if usable else hours")
                df.with_columns(score=pl.when(pl.col("usable")).then(pl.col("marks")).otherwise(pl.col("hours")))  # (1)
            """,
        },
        compare="table",
        choices=("the first value where the yes or no part is True, the second where it is False, and an empty cell "
                 "where it is empty (Polars when/then/otherwise, as Series.zip_with).",),
        also=SAID,
    ),
    Entry(
        word="table.save",
        option="colour_scale_on=",
        data="marks",
        ours="""
            import os
            import tempfile
            table = sdata.get_example("marks")
            page = os.path.join(tempfile.mkdtemp(), "report.html")
            table.save(page, colour_scale_on=["marks"])
            open(page, encoding="utf-8").read()
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # save as report.html, with a colour scale on marks
                styled = df.style.background_gradient(subset=["marks"])               # (1)
                page = styled.set_uuid("simplydata").hide(axis="index").to_html()     # (2)
                '<meta charset="utf-8">\\n' + page                                     # (3)
            """,
        },
        compare="value",
        choices=('the colours "PuBu", pandas\' own, each column on its own scale.',
                 "the row numbers hidden, and one fixed name inside the page, so the same table gives the same file.",
                 "a first line that tells the browser how letters such as é are written (UTF-8).",),
        also=TOLD,
    ),
    Entry(
        word="nums.work_on_bits",
        option='how="count trailing zeros"',
        ours="""
            numbers = sdata.number_list([8, 12, 255, 1])
            numbers.work_on_bits("count trailing zeros")
        """,
        code={
            "Polars": """
                import polars as pl
                values = pl.Series([8, 12, 255, 1], dtype=pl.Int64)
                # work_on_bits("count trailing zeros")
                values.bitwise_trailing_zeros().cast(pl.Int64).to_numpy()            # (1)
            """,
        },
        choices=("each number as a 64-bit whole number (NumPy has no word for these counts).",),
        also=TOLD,
    ),
    Entry(
        word="table.turn_into_swapped_case",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.turn_into_swapped_case("name")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # turn_into_swapped_case("name")
                df.assign(name=df["name"].str.swapcase())   # (1)
            """,
        },
        compare="table",
        choices=("pandas str.swapcase() (Python's rule) on both engines: Polars has no word for it.",),
        also=SAID,
    ),
    Entry(
        word="table.turn_into_backwards_text",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.turn_into_backwards_text("name")
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # turn_into_backwards_text("name")
                df.assign(name=df["name"].str[::-1])   # (1)
            """,
            "Polars": """
                import polars as pl
                df = pl.read_csv("marks.csv")
                # turn_into_backwards_text("name")
                df.with_columns(pl.col("name").str.reverse())
            """,
        },
        compare="table",
        choices=("Polars str.reverse() on both engines, letter by letter.",),
        also=SAID,
    ),
    Entry(
        word="table.repeat_text_in",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.repeat_text_in("name", how_many_times=2)
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # repeat_text_in("name", how_many_times=2)
                df.assign(name=df["name"].str.repeat(2))   # (1)
            """,
        },
        compare="table",
        choices=("pandas str.repeat() on both engines: Polars has no word for it.",),
        also=SAID,
    ),
    Entry(
        word="table.break_text_into_lines_in",
        data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.break_text_into_lines_in("name", line_length=3)
        """,
        code={
            "pandas": """
                import pandas as pd
                df = pd.read_csv("marks.csv")
                # break_text_into_lines_in("name", line_length=3)
                df.assign(name=df["name"].str.wrap(3))   # (1)
            """,
        },
        compare="table",
        choices=("pandas str.wrap() (Python textwrap: words cut when longer than a line) on both engines.",),
        also=SAID,
    ),
]
