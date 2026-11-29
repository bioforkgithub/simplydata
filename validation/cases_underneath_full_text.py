"""The reliability study for the families for 100 % plan, batch 31 (approved by Manish 2026-11-28, T1-T15): the table
words and options for pandas and Polars text, dates, files and JSON, each run on real, published data.

cases_underneath.py loads this file and adds the cases. Each word is compared with pandas, and with Polars in a second
case (simplydata then gets a Polars table, so the Polars side of the word is checked as well), and with base R where R
does the same thing in a few plain lines. The datasets are the study's own (validation/README.md): iris, mtcars and
AirPassengers.

The simplydata side reads its results only with simplydata words (get_column, get_cell_at, count_rows ...). Text
results are counted (how many values, the length of a value), so a value that differs is a count that differs.
"""

from __future__ import annotations

import textwrap


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p and p.strip())


def _both(Case, word, title, dataset, kind, *, ours, pandas, pandas_label, polars, polars_label, setup="",
          r="", option="", r_tolerance=0.0, note=""):
    """Two cases: simplydata on a pandas table against pandas (and R), and on a Polars table against Polars.

    Every comparison is exact (r_tolerance=0.0), except where a case gives a reason in note for R adding up in a
    different order."""
    pandas_case = Case(word, title, dataset, kind, ours=_code(setup, "source = data", ours),
                       parent=_code(setup, pandas), parent_label=pandas_label, parent_tolerance=0.0, r=r,
                       r_tolerance=r_tolerance, option=option, note=note)
    polars_case = Case(word, title + " (a Polars table)", dataset, kind,
                       ours=_code(setup, "import polars as pl", "source = pl.from_pandas(data)", ours),
                       parent=_code(setup, "import polars as pl", "df = pl.from_pandas(data)", polars),
                       parent_label=polars_label, parent_tolerance=0.0, option=option, note=note)
    return [pandas_case, polars_case]


def cases(Case):
    out = []

    def both(*args, **kwargs):
        out.extend(_both(Case, *args, **kwargs))

    both("table.fill_text_to_length_in", "iris: each species name filled with dots to 12 characters at the end",
         "iris", "real data",
         ours="""
             t = sdata.table(source).fill_text_to_length_in("Species", to_length=12, with_character=".")
             v = t.get_column("Species")
             {"values of 12 characters": float(sum(len(x) == 12 for x in v)),
              "dots": float(sum(x.count(".") for x in v))}
         """,
         pandas="""
             v = data["Species"].str.pad(12, side="right", fillchar=".")
             {"values of 12 characters": float((v.str.len() == 12).sum()), "dots": float(v.str.count("[.]").sum())}
         """, pandas_label="pandas Series.str.pad(side=\"right\")",
         polars="""
             v = df["Species"].str.pad_end(12, ".")
             {"values of 12 characters": float((v.str.len_chars() == 12).sum()),
              "dots": float(v.str.count_matches(".", literal=True).sum())}
         """, polars_label="Polars Series.str.pad_end",
         r="""
             v <- formatC(as.character(Species), width = -12, flag = " ")
             v <- gsub(" ", ".", v, fixed = TRUE)
             list(`values of 12 characters` = sum(nchar(v) == 12), dots = sum(nchar(gsub("[^.]", "", v))))
         """)
    both("table.turn_into_sentence_case", "iris: the species in capitals, then a capital for the first letter only",
         "iris", "real data",
         ours="""
             t = sdata.table(source).turn_into_uppercase("Species").turn_into_sentence_case("Species")
             v = t.get_column("Species")
             {"Setosa": float(v.count("Setosa")), "Virginica": float(v.count("Virginica")),
              "small letters after the first": float(sum(x[1:] == x[1:].lower() for x in v))}
         """,
         pandas="""
             v = data["Species"].str.upper().str.capitalize().tolist()
             {"Setosa": float(v.count("Setosa")), "Virginica": float(v.count("Virginica")),
              "small letters after the first": float(sum(x[1:] == x[1:].lower() for x in v))}
         """, pandas_label="pandas Series.str.capitalize()",
         polars="""
             v = df["Species"].to_pandas().str.upper().str.capitalize().tolist()
             {"Setosa": float(v.count("Setosa")), "Virginica": float(v.count("Virginica")),
              "small letters after the first": float(sum(x[1:] == x[1:].lower() for x in v))}
         """, polars_label="pandas Series.str.capitalize() (Polars has no capitalize)")
    both("table.turn_into_standard_characters", "iris: the species names are already in the form NFC (nothing "
         "changes), and NFD of them is the same text (no accents)", "iris", "real data",
         ours="""
             t = sdata.table(source).turn_into_standard_characters("Species", form="NFD")
             {"different species": float(t.count_different_values_in("Species")),
              "setosa rows": float(t.get_column("Species").count("setosa"))}
         """,
         pandas="""
             v = data["Species"].str.normalize("NFD")
             {"different species": float(v.nunique()), "setosa rows": float((v == "setosa").sum())}
         """, pandas_label="pandas Series.str.normalize(\"NFD\")",
         polars="""
             v = df["Species"].str.normalize("NFD")
             {"different species": float(v.n_unique()), "setosa rows": float((v == "setosa").sum())}
         """, polars_label="Polars Series.str.normalize(\"NFD\")")
    both("table.change_part_of_date_in", "AirPassengers: every month moved to the year 2000, the months kept",
         "AirPassengers", "real data",
         ours="""
             t = sdata.table(source)
             t.turn_into_dates("month")
             t.change_part_of_date_in("month", part="year", to=2000)
             t.add_column_with_part_of_date("y", from_column="month", part="year")
             t.add_column_with_part_of_date("m", from_column="month", part="month")
             {"rows in 2000": float(t.get_column("y").count_numbers_that(is_equal_to=2000)),
              "sum of months": float(t.get_column("m").find_total())}
         """,
         pandas="""
             import pandas as pd
             d = pd.to_datetime(data["month"]).map(lambda x: x.replace(year=2000))
             {"rows in 2000": float((d.dt.year == 2000).sum()), "sum of months": float(d.dt.month.sum())}
         """, pandas_label="pandas Timestamp.replace(year=2000)",
         polars="""
             d = df["month"].str.to_date("%Y-%m-%d", strict=False).cast(pl.Datetime("us")).dt.replace(year=2000)
             {"rows in 2000": float((d.dt.year() == 2000).sum()), "sum of months": float(d.dt.month().sum())}
         """, polars_label="Polars Expr.dt.replace(year=2000)")
    both("table.add_column", "mtcars: is the weight per horsepower above 110 a finite number? (hp = 110 divides by 0)",
         "mtcars", "real data", option="is_a_finite_number()",
         ours="""
             t = sdata.table(source).add_column("usable", "is_a_finite_number(wt / (hp - 110))")
             usable = t.get_column("usable")
             {"finite": float(usable.count(True)), "not finite": float(usable.count(False))}
         """,
         pandas="""
             import numpy as np
             with np.errstate(divide="ignore"):
                 ratio = data["wt"] / (data["hp"] - 110)
             finite = np.isfinite(ratio)
             {"finite": float(finite.sum()), "not finite": float((~finite).sum())}
         """, pandas_label="NumPy isfinite",
         polars="""
             ratio = pl.when(pl.col("hp") != 110).then(pl.col("wt") / (pl.col("hp") - 110))
             finite = df.select(ratio.is_finite().fill_null(False)).to_series()
             {"finite": float(finite.sum()), "not finite": float((~finite).sum())}
         """, polars_label="Polars Expr.is_finite()",
         r="""
             r <- wt / (hp - 110)
             list(finite = sum(is.finite(r)), `not finite` = sum(!is.finite(r)))
         """)
    both("table.add_column", "mtcars: horsepower for the cars with a manual gearbox, the quarter-mile time for the "
         "others (a if yes_no else b)", "mtcars", "real data", option="\"a if yes_no else b\"",
         ours="""
             t = sdata.table(source).add_column("manual", "is_a_finite_number(1 / am)")
             t.add_column("value", "hp if manual else qsec")
             {"total": float(t.get_column("value").find_total())}
         """,
         pandas="""
             {"total": float(data["hp"].where(data["am"] == 1, data["qsec"]).sum())}
         """, pandas_label="pandas Series.where",
         polars="""
             v = df["hp"].cast(pl.Float64).zip_with(df["am"] == 1, df["qsec"])
             {"total": float(np.nansum(v.to_numpy()))}
         """, polars_label="Polars Series.zip_with (the values added up by NumPy nansum, as find_total does)",
         r="""
             list(total = sum(ifelse(am == 1, hp, qsec)))
         """, r_tolerance=1e-14,
         note="The 32 values are the same, value for value, on every side; only the adding up differs. Polars' "
              "own sum adds in another order than NumPy's nansum (which find_total uses), so the Polars values are "
              "added up by NumPy and the totals must agree exactly. R's sum() adds in long double precision, so "
              "its total differs in the last bit (R 1994.48, NumPy 1994.4800000000002): R is compared within a "
              "relative 1e-14, the bound for adding 32 positive numbers in another order (31 roundings of at most "
              "2.2e-16 each, 6.9e-15).")
    json_rows = """
        import json
        rows = [json.dumps({"species": s, "sepal": {"length": a, "width": b}})
                for s, a, b in zip(data["Species"], data["Sepal.Length"], data["Sepal.Width"])]
        data = data.assign(raw=rows)
    """
    both("table.split_column", "iris: each row written as JSON text, then read back into one column for each field",
         "iris", "real data", option="written_as=\"json\"", setup=json_rows,
         ours="""
             t = sdata.table(source).split_column("raw", written_as="json")
             {"sepal.length total": t.get_column("sepal.length").find_total(),
              "sepal.width total": t.get_column("sepal.width").find_total(),
              "setosa rows": float(t.get_column("species").count("setosa"))}
         """,
         pandas="""
             import pandas as pd
             fields = pd.json_normalize([json.loads(r) for r in data["raw"]])
             {"sepal.length total": float(fields["sepal.length"].sum()),
              "sepal.width total": float(fields["sepal.width"].sum()),
              "setosa rows": float((fields["species"] == "setosa").sum())}
         """, pandas_label="pandas json_normalize",
         polars="""
             fields = df["raw"].str.json_decode(infer_schema_length=None).struct.unnest()
             {"sepal.length total": float(np.nansum(fields["sepal"].struct.field("length").to_numpy())),
              "sepal.width total": float(np.nansum(fields["sepal"].struct.field("width").to_numpy())),
              "setosa rows": float((fields["species"] == "setosa").sum())}
         """, polars_label="Polars Series.str.json_decode, then unnest (the values added up by NumPy nansum)",
         note="The 150 values read back are the same, value for value, on every side. Polars' own sum adds in "
              "another order than NumPy's nansum (which find_total uses) and gave a total that differs in the last "
              "bit, so the Polars values are added up by NumPy and the totals must agree exactly.")
    both("table.add_column_with_part_of_text", "iris: the sepal width read out of each row's JSON text",
         "iris", "real data", option="from_json_path=", setup=json_rows,
         ours="""
             t = sdata.table(source)
             t.add_column_with_part_of_text("w", from_column="raw", from_json_path="sepal.width")
             t.turn_into_numbers("w")
             {"total": t.get_column("w").find_total(), "values": float(t.get_column("w").count())}
         """,
         pandas="""
             w = [json.loads(r)["sepal"]["width"] for r in data["raw"]]
             {"total": float(np.nansum(w)), "values": float(len(w))}
         """, pandas_label="Python json.loads (pandas has no JSON path word; the values added up by NumPy nansum, as "
                           "find_total does: Python's own sum adds differently before and after Python 3.12)",
         polars="""
             w = df["raw"].str.json_path_match("$.sepal.width").cast(pl.Float64)
             {"total": float(np.nansum(w.to_numpy())), "values": float(w.len())}
         """, polars_label="Polars Series.str.json_path_match (the values added up by NumPy nansum)",
         note="The 150 widths are the same, value for value, on every side. Polars' own sum adds in another order "
              "than NumPy's nansum (which find_total uses) and gave a total that differs in the last bit, so the "
              "Polars values are added up by NumPy and the totals must agree exactly.")
    times = """
        import pandas as pd
        start = pd.Timestamp("2026-01-01 08:00:00")
        data = data.assign(time=start + pd.to_timedelta(data["Sepal.Length"], unit="s"),
                           later=start + pd.to_timedelta(data["Petal.Length"] * 10, unit="s"))
    """
    both("table.add_column_with_part_of_date", "iris: times made from the sepal lengths in seconds; the millisecond "
         "of each", "iris", "real data", option="part=\"millisecond\"", setup=times,
         ours="""
             t = sdata.table(source).add_column_with_part_of_date("ms", from_column="time", part="millisecond")
             {"total": t.get_column("ms").find_total(), "biggest": t.get_column("ms").find_biggest()}
         """,
         pandas="""
             ms = data["time"].dt.microsecond // 1000
             {"total": float(ms.sum()), "biggest": float(ms.max())}
         """, pandas_label="pandas dt.microsecond // 1000",
         polars="""
             ms = df["time"].dt.millisecond()
             {"total": float(ms.sum()), "biggest": float(ms.max())}
         """, polars_label="Polars dt.millisecond()")
    both("table.add_column", "iris: the milliseconds between two times made from the petal and sepal lengths",
         "iris", "real data", option="counted_in=\"milliseconds\"", setup=times,
         ours="""
             t = sdata.table(source).add_column("gap", by_subtracting=["later", "time"], counted_in="milliseconds")
             {"total": t.get_column("gap").find_total(), "smallest": t.get_column("gap").find_smallest()}
         """,
         pandas="""
             gap = (data["later"] - data["time"]) // pd.Timedelta(milliseconds=1)
             {"total": float(gap.sum()), "smallest": float(gap.min())}
         """, pandas_label="pandas (end - start) // Timedelta(milliseconds=1)",
         polars="""
             gap = (df["later"] - df["time"]).dt.total_milliseconds()
             {"total": float(gap.sum()), "smallest": float(gap.min())}
         """, polars_label="Polars dt.total_milliseconds()")
    both("table.save", "iris: a web page of the table with the sepal lengths coloured by value; the colours pandas "
         "gives", "iris", "real data", option="colour_scale_on=",
         ours="""
             import os
             import tempfile
             page = os.path.join(tempfile.mkdtemp(), "iris.html")
             sdata.table(source).save(page, colour_scale_on=["Sepal.Length"])
             text = open(page, encoding="utf-8").read()
             {"coloured cells": float(text.count("background-color")), "darkest": float(text.count("#023858"))}
         """,
         pandas="""
             text = data.style.background_gradient(subset=["Sepal.Length"]).set_uuid("simplydata").to_html()
             {"coloured cells": float(text.count("background-color")), "darkest": float(text.count("#023858"))}
         """, pandas_label="pandas Styler.background_gradient",
         polars="""
             text = df.to_pandas().style.background_gradient(subset=["Sepal.Length"]).set_uuid("simplydata").to_html()
             {"coloured cells": float(text.count("background-color")), "darkest": float(text.count("#023858"))}
         """, polars_label="pandas Styler.background_gradient (a Polars table goes to pandas for its web page)")
    for word, call, pandas, polars, label_pd, label_pl in [
        ("table.turn_into_swapped_case", 'turn_into_swapped_case("Species")', 'data["Species"].str.swapcase()',
         'df["Species"].to_pandas().str.swapcase()', "pandas Series.str.swapcase()",
         "pandas Series.str.swapcase() (Polars has no swapcase)"),
        ("table.turn_into_backwards_text", 'turn_into_backwards_text("Species")', 'data["Species"].str[::-1]',
         'df["Species"].str.reverse().to_pandas()', "pandas str[::-1]", "Polars Series.str.reverse()"),
        ("table.repeat_text_in", 'repeat_text_in("Species", how_many_times=3)', 'data["Species"].str.repeat(3)',
         'df["Species"].to_pandas().str.repeat(3)', "pandas Series.str.repeat(3)",
         "pandas Series.str.repeat(3) (Polars has no repeat for text)"),
        ("table.break_text_into_lines_in", 'break_text_into_lines_in("Species", line_length=4)',
         'data["Species"].str.wrap(4)', 'df["Species"].to_pandas().str.wrap(4)', "pandas Series.str.wrap(4)",
         "pandas Series.str.wrap(4) (Polars has no wrap)"),
    ]:
        both(word, f"iris: {call.split('(')[0].replace('_', ' ')} on the species names; the values counted",
             "iris", "real data",
             ours=f"""
                 v = sdata.table(source).{call}.get_column("Species")
                 {{"characters": float(sum(len(x) for x in v)), "different values": float(len(set(v))),
                  "first letters capital": float(sum(x[:1].isupper() for x in v))}}
             """,
             pandas=f"""
                 v = {pandas}.tolist()
                 {{"characters": float(sum(len(x) for x in v)), "different values": float(len(set(v))),
                  "first letters capital": float(sum(x[:1].isupper() for x in v))}}
             """, pandas_label=label_pd,
             polars=f"""
                 v = {polars}.tolist()
                 {{"characters": float(sum(len(x) for x in v)), "different values": float(len(set(v))),
                  "first letters capital": float(sum(x[:1].isupper() for x in v))}}
             """, polars_label=label_pl)
    out.append(Case("nums.work_on_bits", "mtcars: the trailing zero bits of each horsepower (powers of 2 in it)",
                    "mtcars", "real data", option="how=\"count trailing zeros\"",
                    ours="""
                        n = sdata.table(data).get_column("hp").work_on_bits("count trailing zeros")
                        {"total": float(n.find_total()), "biggest": float(n.find_biggest())}
                    """,
                    parent="""
                        import polars as pl
                        z = pl.Series(data["hp"].to_numpy(), dtype=pl.Int64).bitwise_trailing_zeros()
                        {"total": float(z.sum()), "biggest": float(z.max())}
                    """, parent_label="Polars Series.bitwise_trailing_zeros()", parent_tolerance=0.0,
                    r="""
                        tz <- sapply(hp, function(v) { k <- 0; while (v %% 2 == 0) { v <- v %/% 2; k <- k + 1 }; k })
                        list(total = sum(tz), biggest = max(tz))
                    """, r_tolerance=0.0))
    out.append(Case("sdata.number_grid", "mtcars: the table of mpg, wt and hp as a grid, times itself turned round "
                    "(the cross products, as pandas DataFrame.dot)", "mtcars", "real data", option="a table",
                    ours="""
                        t = sdata.table(data).keep_columns("mpg", "wt", "hp")
                        grid = sdata.number_grid(t)
                        cross = grid.swap_rows_and_columns().multiply_as_matrix_by(sdata.number_grid(t))
                        {"mpg x mpg": cross.get_number_at(1, 1), "wt x hp": cross.get_number_at(2, 3)}
                    """,
                    parent="""
                        x = data[["mpg", "wt", "hp"]]
                        cross = x.T.dot(x)
                        {"mpg x mpg": float(cross.loc["mpg", "mpg"]), "wt x hp": float(cross.loc["wt", "hp"])}
                    """, parent_label="pandas DataFrame.dot", parent_tolerance=1e-12,
                    r="""
                        x <- cbind(mpg, wt, hp)
                        cp <- crossprod(x)
                        list(`mpg x mpg` = cp[1, 1], `wt x hp` = cp[2, 3])
                    """, r_tolerance=1e-12))
    return out
