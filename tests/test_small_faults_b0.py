"""Two faults the re-measure found (2026-12-02); each test failed on main 8391c39."""
import webbrowser

import pandas as pd
import pytest

import simplydata as sdata
from simplydata._errors import SimplydataError

webbrowser.open = lambda *a, **k: False


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
def test_a_one_column_table_given_as_a_column_is_that_column(fast):
    # sdata.table({"date": make_run_of_dates(...), ...}) filled the cells with {'date': ...} (a table loops as rows)
    dates = sdata.make_run_of_dates("2026-01-01", how_many=3)
    t = sdata.table({"date": dates, "a": [1, 2, 3]}, fast=fast)
    assert t.get_column_names() == ["date", "a"]
    got = list(t.get_column("date"))
    assert [pd.Timestamp(d) for d in got] == list(pd.date_range("2026-01-01", periods=3))
    assert t.get_row(0)["a"] == 1


def test_a_table_with_several_columns_given_as_a_column_stops_and_shows_how():
    two = sdata.table({"x": [1, 2], "y": [3, 4]})
    with pytest.raises(SimplydataError) as caught:
        sdata.table({"both": two, "z": [5, 6]})
    assert 'get_column("x")' in str(caught.value)


def test_square_root_scale_on_words_names_its_own_word(tmp_path):
    chart = sdata.chart(sdata.get_example("marks")).use_scale_x("square root").draw_bars(x="name", y="marks")
    with pytest.raises(SimplydataError) as caught:
        chart.save(str(tmp_path / "c.png"))
    message = str(caught.value)
    assert 'use_scale_x("square root")' in message and "log" not in message.split("\n")[0]


def _eta_from_effectsize(table, outcome, columns, test_type):
    """effectsize::eta_squared(partial = TRUE) called directly in R on the same model, whichever column R gives."""
    from simplydata._r import r_call

    frame = table.as_pandas()
    values = {"y": frame[outcome].to_numpy(dtype=float)}
    for i, c in enumerate(columns):
        values[f"g{i}"] = frame[c].astype(str).to_numpy()
    code = (f"d <- data.frame({', '.join(values)}); "
            f"m <- lm(y ~ {' + '.join(f'factor(g{i})' for i in range(len(columns)))}, data = d); "
            f"e <- effectsize::eta_squared(car::Anova(m, type = {test_type}), partial = TRUE, verbose = FALSE); "
            "as.numeric(e[[2]])")
    return list(r_call(code, packages=("car", "effectsize"), _cite=False, **values))


@pytest.mark.parametrize("test_type", ["type 2", "type 3"])
def test_partial_eta_squared_with_one_column_comes_from_effectsize(needs_r, test_type):
    # with one term R effectsize names its column Eta2, not Eta2_partial: explain() stopped with float(None)
    marks = sdata.get_example("marks")
    got = marks.explain("marks", using=["class"], table_of_tests=test_type).as_pandas()
    row = got[got["term"] == f"class (test, {test_type})"].iloc[0]
    expected = _eta_from_effectsize(marks, "marks", ["class"], 2 if test_type == "type 2" else 3)
    assert len(expected) == 1
    assert row["partial eta-squared"] == pytest.approx(expected[0], rel=1e-9)


def test_partial_eta_squared_with_several_columns_still_comes_from_effectsize(needs_r):
    marks = sdata.get_example("marks")
    got = marks.explain("marks", using=["class", "subject"], table_of_tests="type 2").as_pandas()
    expected = _eta_from_effectsize(marks, "marks", ["class", "subject"], 2)
    etas = [got[got["term"] == f"{c} (test, type 2)"].iloc[0]["partial eta-squared"] for c in ("class", "subject")]
    assert etas == pytest.approx(expected, rel=1e-9)


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
@pytest.mark.parametrize("typed", ["nmds 1", "nmds_1", "Nmds1"])
def test_column_not_found_suggests_the_name_written_with_other_capitals_or_spaces(fast, typed):
    t = sdata.table({"NMDS1": [0.1, 0.2], "NMDS2": [0.3, 0.4], "site": ["a", "b"]}, fast=fast)
    with pytest.raises(SimplydataError) as caught:
        t.get_column(typed)
    assert 'Did you mean "NMDS1"?' in str(caught.value)


# ---------------------------------------------------------------- exercise-book pilot (2026-12-02)
@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
def test_every_without_the_date_column_in_the_groups_shows_how_to_add_it(fast):
    # every= groups a date column IN for_each_group_in= (the docstrings); the error said turn_into_dates("shop")
    shop = sdata.table(sdata.get_example("shop").as_pandas(), fast=fast)
    with pytest.raises(SimplydataError) as caught:
        shop.find_total_of("sales", for_each_group_in="shop", every="month")
    message = str(caught.value)
    code = 'for_each_group_in=["shop", "date"], every="month"'
    assert code in message
    # the right way comes first; the text hint (kept, test_every_errors) is only an "if"
    assert "turn_into_dates" not in message.split(code)[0]
    shown = shop.find_total_of("sales", for_each_group_in=["shop", "date"], every="month")  # the code it shows works
    assert len(shown) == 6


def _on(name, fast):
    return sdata.table(sdata.get_example(name).as_pandas(), fast=fast)


SAYS_WHAT_IT_DID = [
    ("marks", lambda t: t.rename_column("marks", to="score"), 'Renamed "marks" to "score".\n'),
    ("marks", lambda t: t.add_column("half", from_column="marks", divide_by=2),
     'Added the column "half"; the table now has 7 columns.\n'),
    ("marks", lambda t: t.add_column("marks", from_column="marks", divide_by=2), 'Replaced the column "marks".\n'),
    ("marks", lambda t: t.add_group_column("grade", from_column="marks", cut_at=[40, 60, 80],
                                           names=["D", "C", "B", "A"]),
     'Groups in "grade": "D": 3 rows, "C": 18 rows, "B": 25 rows, "A": 8 rows.\n'),
    ("shop", lambda t: t.add_column_with_part_of_date("weekday", from_column="date", part="weekday name"),
     'Added the column "weekday" (part="weekday name" of "date"); the table now has 5 columns.\n'),
    ("weather", lambda t: t.keep_columns("month", "city", "temperature")
     .spread_into_columns(names_from="city", values_from="temperature"), None),
    ("marks", lambda t: t.remove_extra_spaces_in("name"), 'Removed extra spaces in "name": 0 cells changed.\n'),
]


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
@pytest.mark.parametrize("example, step, said", SAYS_WHAT_IT_DID, ids=range(len(SAYS_WHAT_IT_DID)))
def test_words_that_change_the_table_say_what_they_did(fast, example, step, said, capsys):
    # docs/zen_of_python.md: each step says what it did, as keep_rows_where, sort_by and fill_empty_cells_in do
    table = _on(example, fast)
    capsys.readouterr()
    step(table)
    out = capsys.readouterr().out
    if said is None:
        assert out.strip(), "the step printed nothing"
    else:
        assert out == said
    with sdata.hide_answer_lines():  # the quiet block still hides the new sentences
        step(_on(example, fast))
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("fast", [False, True], ids=["pandas", "fast"])
def test_spread_and_remove_extra_spaces_count_what_they_changed(fast, capsys):
    weather = _on("weather", fast).keep_columns("month", "city", "temperature")
    capsys.readouterr()
    weather.spread_into_columns(names_from="city", values_from="temperature")
    out = capsys.readouterr().out
    assert out.startswith('Spread "city" into 3 new columns, filled from "temperature": the table now has 12 rows '
                          "and 4 columns.")
    assert weather.get_column_names()[0] == "month" and len(weather) == 12
    t = sdata.table({"name": ["  Asha", "Ben  Lee", "Chen", None]}, fast=fast)
    t.remove_extra_spaces_in("name")
    assert capsys.readouterr().out == 'Removed extra spaces in "name": 2 cells changed.\n'
    assert t.get_column("name") == ["Asha", "Ben Lee", "Chen", None]
