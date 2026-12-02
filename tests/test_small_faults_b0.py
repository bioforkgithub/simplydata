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
