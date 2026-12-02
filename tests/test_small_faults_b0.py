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
