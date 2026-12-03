"""The exercise-pilot changes the owner decided on 2026-12-03 (RESUME.md); each test failed on reflex-names 0b8d850."""
import webbrowser

import pandas as pd
import polars as pl
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError

webbrowser.open = lambda *a, **k: False

ENGINES = pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])


def _on(name, fast):
    return sdata.table(sdata.get_example(name).as_pandas(), fast=fast)


# ---------------------------------------------------------------- 1. keep_columns / remove_columns say what they did
@ENGINES
@pytest.mark.parametrize("step, said, left", [
    (lambda t: t.keep_columns("month", "city", "temperature"), "Kept 3 columns: month, city, temperature.\n",
     ["month", "city", "temperature"]),
    (lambda t: t.keep_columns(["temperature", "month"]), "Kept 2 columns: temperature, month.\n",
     ["temperature", "month"]),
    (lambda t: t.remove_columns("rain", "wind_speed"), "Removed 2 columns: rain, wind_speed. 5 columns left.\n",
     ["month", "month_number", "city", "temperature", "wind_direction"]),
    (lambda t: t.remove_columns("rain"), "Removed 1 column: rain. 6 columns left.\n",
     ["month", "month_number", "city", "temperature", "wind_direction", "wind_speed"]),
])
def test_keep_and_remove_columns_by_name_say_what_they_did(fast, step, said, left, capsys):
    table = _on("weather", fast)
    capsys.readouterr()
    step(table)
    assert capsys.readouterr().out == said
    assert table.get_column_names() == left
    with sdata.hide_answer_lines():  # the quiet block hides the sentence
        step(_on("weather", fast))
    assert capsys.readouterr().out == ""


# ---------------------------------------------------------------- 2. the chain note says undo() is the lighter way
@ENGINES
def test_the_chain_note_says_undo_is_lighter_than_a_copy(fast, capsys):
    table = _on("marks", fast)
    capsys.readouterr()
    table.keep_rows_where("marks", is_above=40).keep_first_rows(30)
    out = capsys.readouterr().out
    assert ("(The table was changed: table.undo() takes back this line. To keep the original, start the chain with "
            "table.make_copy(); if you only want to step back, undo() is lighter, because it needs no second copy of "
            "the table.)") in out
    assert out.count("The table was changed") == 1


# ---------------------------------------------------------------- 3. get_different_values_in has its own sentence
@ENGINES
def test_get_different_values_in_says_the_values_in_first_appearance_order(fast, capsys):
    df = pd.DataFrame({"city": ["Oslo", "Bergen", "Oslo", "Tromso", None]})
    table = sdata.table(df, fast=fast)
    capsys.readouterr()
    values = table.get_different_values_in("city")
    out = capsys.readouterr().out
    assert values == list(df["city"].dropna().unique())  # pandas Series.unique(): order of first appearance
    assert 'The 3 different values in "city", in the order they first appear: "Oslo", "Bergen", "Tromso".' in out
    assert "has 3 different values" not in out  # not count_different_values_in's sentence again


# ---------------------------------------------------------------- 4. weekday and month names keep calendar order
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def _shop_with_names(fast):
    table = _on("shop", fast)
    with sdata.hide_answer_lines():
        table.add_column_with_part_of_date("weekday", from_column="date", part="weekday name")
        table.add_column_with_part_of_date("month", from_column="date", part="month name")
    return table


def _shop_pandas():
    df = sdata.get_example("shop").as_pandas()
    df["weekday"] = pd.Categorical(df["date"].dt.day_name(), categories=WEEKDAYS, ordered=True)
    df["month"] = pd.Categorical(df["date"].dt.month_name(), categories=MONTHS, ordered=True)
    return df


def _ordered(table, column):
    dtype = table._frame.to_native()[column].dtype
    return dtype == pl.Enum(WEEKDAYS if column == "weekday" else MONTHS) or getattr(dtype, "ordered", False)


@ENGINES
def test_weekday_and_month_names_are_the_parents_ordered_types(fast):
    native = _shop_with_names(fast)._frame.to_native()
    if fast:
        assert native.schema["weekday"] == pl.Enum(WEEKDAYS) and native.schema["month"] == pl.Enum(MONTHS)
    else:
        assert native["weekday"].dtype == pd.CategoricalDtype(WEEKDAYS, ordered=True)
        assert native["month"].dtype == pd.CategoricalDtype(MONTHS, ordered=True)
    expected = _shop_pandas()
    assert list(native["weekday"]) == list(expected["weekday"]) and list(native["month"]) == list(expected["month"])


@ENGINES
@pytest.mark.parametrize("biggest_first", [False, True])
def test_sort_by_a_weekday_name_follows_the_calendar_as_the_parents_sort(fast, biggest_first, capsys):
    table = _shop_with_names(fast)
    capsys.readouterr()
    table.sort_by("weekday", biggest_first=biggest_first)
    ends = "Sunday to Monday" if biggest_first else "Monday to Sunday"
    assert f"({ends}, the column's own order)" in capsys.readouterr().out
    df = _shop_pandas()
    by_pandas = df.sort_values("weekday", ascending=not biggest_first, kind="stable")  # ordered Categorical sort
    by_polars = (pl.from_pandas(sdata.get_example("shop").as_pandas())
                 .with_columns(pl.col("date").dt.strftime("%A").cast(pl.Enum(WEEKDAYS)).alias("weekday"))
                 .sort("weekday", descending=biggest_first, maintain_order=True))  # Polars Enum sort
    assert table.get_column("weekday") == list(by_pandas["weekday"]) == by_polars["weekday"].to_list()
    assert list(table.get_column("date")) == list(by_pandas["date"].dt.to_pydatetime())


@ENGINES
def test_count_each_lists_only_the_names_there_ties_in_calendar_order(fast):
    table = _shop_with_names(fast)
    with sdata.hide_answer_lines():
        counts = table.count_each("month")
        days = table.count_each("weekday")
    expected = _shop_pandas()["month"].value_counts()  # pandas: biggest first, ties in the categories' order
    expected = expected[expected > 0]  # the months no row has are left out, as Polars Enum value_counts does
    assert counts.get_column("month") == list(expected.index) == ["January", "March", "February"]
    assert list(counts.get_column("count")) == list(expected)
    # the shop data starts on a Thursday: ties now go Monday first (calendar), no longer Thursday first
    expected = _shop_pandas()["weekday"].value_counts()
    assert days.get_column("weekday") == list(expected.index) == [d for d in WEEKDAYS if d != "Wednesday"] + [
        "Wednesday"]


@ENGINES
def test_groups_and_cross_tables_follow_the_calendar(fast):
    table = _shop_with_names(fast)
    with sdata.hide_answer_lines():
        averages = table.find_average_of("sales", for_each_group_in="weekday")
        cross = table.count_rows(for_each_group_in="shop", across="month")
    expected = _shop_pandas().groupby("weekday", observed=True)["sales"].mean()
    assert averages.get_column("weekday") == WEEKDAYS == list(expected.index)
    assert list(averages.get_column("sales")) == pytest.approx(list(expected))
    assert cross.get_column_names() == ["shop", "January", "February", "March"]


@ENGINES
def test_other_words_still_work_on_weekday_names_in_order(fast, tmp_path):
    table = _shop_with_names(fast)
    assert _ordered(table, "weekday")
    with sdata.hide_answer_lines():
        mondays = table.make_copy().keep_rows_where('weekday == "Monday"')
        column = table.get_column("weekday")
        table.save(tmp_path / "shop.csv")
    assert len(mondays) == int((_shop_pandas()["weekday"] == "Monday").sum())
    assert type(column) is list and all(type(v) is str for v in column)
    assert pd.read_csv(tmp_path / "shop.csv")["weekday"].tolist() == list(_shop_pandas()["weekday"].astype(str))


@ENGINES
def test_a_bar_chart_shows_the_months_there_in_calendar_order(fast):
    table = _shop_with_names(fast)
    assert _ordered(table, "month")  # all twelve names in order, but the chart shows the three the table has
    chart = sdata.chart(table).draw_bars(x="month", y="sales")
    axes = chart.as_matplotlib().axes[0]
    assert [label.get_text() for label in axes.get_xticklabels()] == ["January", "February", "March"]


@ENGINES
def test_join_matches_month_names_with_plain_text(fast):
    table = _shop_with_names(fast)
    other = sdata.table({"month": ["March", "February", "January"], "season": ["spring", "winter", "winter"]},
                        fast=fast)
    with sdata.hide_answer_lines():
        table.join_with(other, using="month")
        assert table.count_rows() == 180 and set(table.get_column("season")) == {"spring", "winter"}
        plain = sdata.table({"month": ["January", "June"]}, fast=fast)
        plain.join_with(_shop_with_names(fast).keep_columns("month", "shop"), using="month",
                        keep="all rows from this table")
    assert plain.count_rows() == 63  # 62 January rows (31 days, 2 shops) and June with no partner
    odd = sdata.table({"month": ["March", "Spring"], "season": ["spring", "?"]}, fast=fast)
    with pytest.raises(SimplydataError, match=r'table.turn_into_text\("month"\)'):
        _shop_with_names(fast).join_with(odd, using="month")


@ENGINES
def test_writing_another_name_into_weekday_names_points_to_turn_into_text(fast):
    table = _shop_with_names(fast)
    with pytest.raises(SimplydataError, match=r'"Mon" is not one of them.*table.turn_into_text\("weekday"\)'):
        table.replace_values_in("weekday", "Monday", with_value="Mon")
    with pytest.raises(SimplydataError, match=r'table.turn_into_text\("weekday"\)'):
        table.replace_values_in("weekday", {"Monday": "Mon"})
    with sdata.hide_answer_lines():
        table.replace_values_in("weekday", "Sunday", with_value="Saturday")
        table.turn_into_text("weekday").replace_values_in("weekday", "Monday", with_value="Mon")
    assert "Mon" in table.get_column("weekday") and "Sunday" not in table.get_column("weekday")


# ---------------------------------------------------------------- 5. get_cell_where: one cell picked by a condition
@ENGINES
def test_get_cell_where_gives_the_one_cell_as_pandas_loc_and_polars_filter(fast, capsys):
    table = _on("weather", fast)
    capsys.readouterr()
    value = table.get_cell_where('city == "Frostby" and month == "Mar"', column="temperature")
    df = sdata.get_example("weather").as_pandas()
    assert value == df.loc[(df["city"] == "Frostby") & (df["month"] == "Mar"), "temperature"].item()  # pandas
    assert value == pl.from_pandas(df).filter((pl.col("city") == "Frostby") & (pl.col("month") == "Mar")).item(
        0, "temperature")  # Polars
    assert type(value) is float and capsys.readouterr().out == ""  # it only looks, as get_cell_at
    assert table.count_rows() == 36  # the table does not change


@ENGINES
@pytest.mark.parametrize("condition, said", [
    ('city == "Frostby" and month == "Maz"', "No row meets the condition"),
    ('city == "Frostby"', "12 rows meet the condition"),
])
def test_get_cell_where_stops_kindly_unless_exactly_one_row_meets_it(fast, condition, said):
    with pytest.raises(SimplydataError) as stop:
        _on("weather", fast).get_cell_where(condition, column="temperature")
    message = str(stop.value)
    assert said in message and "exactly one row" in message
    assert f"table.keep_rows_where('{condition}').get_column(\"temperature\")" in message


def test_get_cell_where_needs_a_written_condition_and_a_column():
    table = _on("weather", False)
    with pytest.raises(SimplydataError, match="written condition"):
        table.get_cell_where("city", column="temperature")
    with pytest.raises(SimplydataError, match="column="):
        table.get_cell_where('city == "Frostby" and month == "Mar"')


# ---------------------------------------------------------------- 6. use_scale_z: the z-axis sibling of use_scale_x/y
def _dots_3d():
    return sdata.chart(sdata.get_example("marks")).draw_dots_3d(x="hours", y="height", z="marks")


@pytest.mark.parametrize("value", ["even", "linear"])
def test_use_scale_z_even_goes_back_from_a_log_scale(value, capsys):
    ax = _dots_3d().use_log_scale_z().use_scale_z(value)._render().axes[0]
    assert ax.get_zscale() == "linear"  # matplotlib's name for it
    if value == "linear":
        assert '"even"' in capsys.readouterr().out


@pytest.mark.parametrize("value, matplotlib_name", [("square root", "function"), ("logit", "logit"),
                                                    ("asinh", "asinh")])
def test_use_scale_z_takes_the_other_scales_of_its_siblings(value, matplotlib_name):
    data = sdata.table({"x": [1.0, 2.0, 3.0], "y": [2.0, 1.0, 3.0], "share": [0.2, 0.5, 0.9]})
    chart = sdata.chart(data).draw_dots_3d(x="x", y="y", z="share").use_scale_z(value)
    assert chart._render().axes[0].get_zscale() == matplotlib_name  # Axes3D.set_zscale


def test_use_log_scale_z_after_use_scale_z_keeps_one_scale():
    ax = _dots_3d().use_scale_z("square root").use_log_scale_z()._render().axes[0]
    assert ax.get_zscale() == "log"


def test_use_scale_z_on_a_flat_chart_says_it_needs_3d():
    chart = sdata.chart(sdata.get_example("marks")).draw_dots(x="hours", y="marks")
    with pytest.raises(SimplydataError, match="3D"):  # said at the word, as use_log_scale_z
        chart.use_scale_z("square root")
