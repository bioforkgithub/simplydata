"""Tests for the summary words: numbers checked against plain pandas, NumPy and SciPy."""

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

import simplydata as sdata
from simplydata import SimplydataError
from simplydata.table import table as make_table
from simplydata.table.summaries import GROUPS_IN_SENTENCE, _p_clause, _p_sentence, _say_number, _strength
from conftest import example_frame

ENGINES = ["pandas", "polars"]

WORDS = {
    "find_average_of": ("average", lambda s: s.mean()),
    "find_median_of": ("median", lambda s: s.median()),
    "find_total_of": ("total", lambda s: s.sum()),
    "find_smallest_of": ("smallest", lambda s: s.min()),
    "find_biggest_of": ("biggest", lambda s: s.max()),
    "find_standard_deviation_of": ("standard deviation", lambda s: s.std(ddof=1)),
}


@pytest.fixture
def gappy():
    """Marks with empty cells, including a group with only one number and an empty class."""
    return pd.DataFrame({
        "class": ["A", "A", "A", "B", "B", "B", "C", "C", None],
        "subject": ["maths", "art", "maths", "art", "maths", "art", "maths", "art", "maths"],
        "marks": [50.0, np.nan, 70.0, 40.0, 80.0, np.nan, 90.0, np.nan, 60.0],
        "hours": [1.0, 2.0, 3.0, 2.0, 5.0, 1.0, 6.0, 4.0, np.nan],
        "name": list("abcdefghi"),
        "passed": [True] * 9,
    })


def make(data, engine):
    if engine == "polars":
        pl = pytest.importorskip("polars")
        return make_table(data, fast=True)
    return make_table(data)


def snapshot(t):
    return t._frame.to_pandas().copy()


def unchanged(t, before):
    pd.testing.assert_frame_equal(t._frame.to_pandas(), before)
    assert t._history == []


@pytest.fixture(params=ENGINES)
def engine(request):
    return request.param


# ---------------------------------------------------------------- plain numbers
@pytest.mark.parametrize("word", list(WORDS))
def test_single_number_matches_pandas(word, engine, marks, capsys):
    t = make(marks, engine)
    before = snapshot(t)
    for col in ("marks", "height", "test"):
        got = getattr(t, word)(col)
        assert isinstance(got, (int, float)) and not isinstance(got, np.generic)
        assert got == pytest.approx(WORDS[word][1](marks[col]))
    out = capsys.readouterr().out
    assert "Note" not in out  # no empty cells: no note, only the sentence for each answer
    start = WORDS[word][0]
    assert out.splitlines()[0] == f'The {start} of "marks" is {_say_number(WORDS[word][1](marks["marks"]))} (24 values).'
    unchanged(t, before)


def test_standard_deviation_is_sample(engine, marks):
    t = make(marks, engine)
    assert t.find_standard_deviation_of("marks") == pytest.approx(np.std(marks["marks"].to_numpy(), ddof=1))
    assert t.find_standard_deviation_of("marks") != pytest.approx(np.std(marks["marks"].to_numpy(), ddof=0))


@pytest.mark.parametrize("word", list(WORDS))
def test_empty_cells_skipped_with_note(word, engine, gappy, capsys):
    t = make(gappy, engine)
    before = snapshot(t)
    got = getattr(t, word)("marks")
    assert got == pytest.approx(WORDS[word][1](gappy["marks"].dropna()))
    assert capsys.readouterr().out.startswith('Note: 3 empty cells in "marks" were skipped.\n')
    unchanged(t, before)


def test_one_empty_cell_note(engine, gappy, capsys):
    t = make(gappy, engine)
    t.find_average_of("hours")
    assert capsys.readouterr().out.startswith('Note: 1 empty cell in "hours" was skipped.\n')


def test_nan_in_polars_counts_as_empty():
    pl = pytest.importorskip("polars")
    t = make_table(pl.DataFrame({"x": [1.0, float("nan"), 3.0, None]}))
    assert t.find_average_of("x") == pytest.approx(2.0)


def test_all_empty_gives_nan(engine):
    data = pd.DataFrame({"g": ["a", "b"], "x": [np.nan, np.nan]})
    t = make(data, engine)
    assert math.isnan(t.find_average_of("x"))
    assert math.isnan(t.find_standard_deviation_of("x"))


# ---------------------------------------------------------------- for_each
@pytest.mark.parametrize("word", list(WORDS))
def test_for_each_matches_pandas_groupby(word, engine, gappy, capsys):
    t = make(gappy, engine)
    before = snapshot(t)
    _, calc = WORDS[word]
    summary = getattr(t, word)("marks", for_each_group_in="class")
    assert summary is not t and summary._is_simplydata_table
    got = summary._done()
    if engine == "polars":
        got = got.to_pandas()
    assert list(got.columns) == ["class", "marks"]  # D7: the column keeps its name, as pandas groupby().mean()
    expected = gappy.groupby("class", dropna=False)["marks"].agg(calc)
    # sorted by group, empty group last
    assert got["class"].iloc[:3].tolist() == ["A", "B", "C"]
    assert pd.isna(got["class"].iloc[3])
    for key, value in zip(got["class"], got["marks"]):
        want = expected[np.nan] if pd.isna(key) else expected[key]
        if pd.isna(want):
            assert pd.isna(value)  # e.g. SD of a single number
        else:
            assert value == pytest.approx(want)
    assert capsys.readouterr().out.startswith('Note: 3 empty cells in "marks" were skipped.\n')
    unchanged(t, before)


def test_for_each_many_columns(engine, gappy, capsys):
    t = make(gappy, engine)
    before = snapshot(t)
    got = t.find_average_of(["marks", "hours"], for_each_group_in=["class", "subject"])._done()
    if engine == "polars":
        got = got.to_pandas()
    assert list(got.columns) == ["class", "subject", "marks", "hours"]  # D7 extended: each column keeps its name
    expected = (gappy.groupby(["class", "subject"], dropna=False)[["marks", "hours"]].mean()
                .reset_index().sort_values(["class", "subject"], na_position="last").reset_index(drop=True))
    assert got["class"].tolist()[:-1] == expected["class"].tolist()[:-1]
    assert got["subject"].tolist() == expected["subject"].tolist()
    np.testing.assert_allclose(got["marks"], expected["marks"], equal_nan=True)
    np.testing.assert_allclose(got["hours"], expected["hours"], equal_nan=True)
    assert capsys.readouterr().out.startswith('Note: empty cells were skipped: 3 in "marks", 1 in "hours".\n')
    unchanged(t, before)


def test_list_without_for_each_gives_one_row_table(engine, marks):
    t = make(marks, engine)
    got = t.find_total_of(["marks", "height"])._done()
    if engine == "polars":
        got = got.to_pandas()
    assert list(got.columns) == ["total of marks", "total of height"]
    assert got["total of marks"].iloc[0] == pytest.approx(marks["marks"].sum())
    assert got["total of height"].iloc[0] == pytest.approx(marks["height"].sum())


def test_pandas_result_has_clean_index(marks):
    got = make_table(marks).find_average_of("marks", for_each_group_in="class")._done()
    assert got.index.tolist() == [0, 1]


def test_summary_works_with_chart_and_save(engine, marks, tmp_path):
    summary = make(marks, engine).find_average_of("marks", for_each_group_in="class")
    chart = summary.start_chart().draw_bars(x="class", y="marks")  # D7: the column keeps its name
    assert len(chart._render().axes[0].patches) == 2
    summary.save(tmp_path / "summary.csv")
    back = pd.read_csv(tmp_path / "summary.csv")
    assert back["marks"].tolist() == pytest.approx(marks.groupby("class")["marks"].mean().tolist())


def test_engine_kept(engine, marks):
    t = make(marks, engine)
    assert t.find_average_of("marks", for_each_group_in="class")._engine == t._engine
    assert t.count_each("class")._engine == t._engine


# ---------------------------------------------------------------- counting
def test_count_rows(engine, gappy, capsys):
    t = make(gappy, engine)
    before = snapshot(t)
    assert t.count_rows() == 9 and isinstance(t.count_rows(), int)
    got = t.count_rows(for_each_group_in="class")._done()
    if engine == "polars":
        got = got.to_pandas()
    assert list(got.columns) == ["class", "count"]
    assert got["class"].tolist()[:3] == ["A", "B", "C"] and pd.isna(got["class"].iloc[3])
    assert got["count"].tolist() == [3, 3, 2, 1]
    two = t.count_rows(for_each_group_in=["class", "subject"])._done()
    if engine == "polars":
        two = two.to_pandas()
    assert two["count"].sum() == 9
    expected = gappy.groupby(["class", "subject"], dropna=False).size()
    assert len(two) == len(expected)
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "The table has 9 rows."
    assert out[2] == 'Rows for each "class": A 3, B 3, C 2, (empty) 1.'
    unchanged(t, before)


def test_count_each(engine, gappy):
    t = make(gappy, engine)
    before = snapshot(t)
    got = t.count_each("subject", in_percent=True)._done()  # owner, 2026-12-02, rank 11
    if engine == "polars":
        got = got.to_pandas()
    assert list(got.columns) == ["subject", "count", "percent"]
    expected = gappy["subject"].value_counts()
    assert got["subject"].tolist() == expected.index.tolist() == ["maths", "art"]
    assert got["count"].tolist() == expected.tolist() == [5, 4]
    assert got["percent"].tolist() == [55.6, 44.4]
    # empty cells are a value of their own, and ties keep the order they first appear (pandas value_counts)
    cls = t.count_each("class", in_percent=True)._done()
    if engine == "polars":
        cls = cls.to_pandas()
    assert cls["class"].tolist()[:3] == ["A", "B", "C"] and pd.isna(cls["class"].iloc[3])
    assert cls["count"].tolist() == [3, 3, 2, 1]
    assert cls["percent"].sum() == pytest.approx(100, abs=0.2)
    unchanged(t, before)


def test_count_each_numbers(engine, marks):
    got = make(marks, engine).count_each("test")._done()
    if engine == "polars":
        got = got.to_pandas()
    assert got["test"].tolist() == [1, 2, 3] and got["count"].tolist() == [8, 8, 8]


# ---------------------------------------------------------------- correlation
@pytest.mark.parametrize("method", ["pearson", "spearman"])
def test_correlation_matches_scipy(engine, marks, method, capsys):
    t = make(marks, engine)
    before = snapshot(t)
    r = t.find_correlation_between("marks", "height", test_method=method)
    fn = stats.pearsonr if method == "pearson" else stats.spearmanr
    want_r, want_p = fn(marks["marks"], marks["height"])
    assert isinstance(r, float)
    assert r == pytest.approx(want_r)
    out = capsys.readouterr().out
    # the r sentence and the p-value sentence (without R, a note says where the Spearman interval comes from)
    assert len([line for line in out.splitlines() if not line.startswith("Note:")]) == 2
    assert f"r = {want_r:.2f}" in out and _strength(want_r) in out
    assert _p_sentence(want_p, "there were truly no link", "a link this strong or stronger",
                       "that there is no link") in out
    unchanged(t, before)


def test_correlation_skips_empty_rows(engine, gappy, capsys):
    t = make(gappy, engine)
    r = t.find_correlation_between("hours", "marks")
    both = gappy[["hours", "marks"]].dropna()
    assert r == pytest.approx(stats.pearsonr(both["hours"], both["marks"])[0])
    out = capsys.readouterr().out.splitlines()
    assert out[0] == 'Note: 4 rows with an empty cell in "hours" or "marks" were skipped.'
    assert "5 rows" in out[1]


def test_correlation_words_on_example():
    t = make_table(sdata.get_example("marks"))
    r = t.find_correlation_between("hours", "marks")
    ex = example_frame("marks")
    assert r == pytest.approx(stats.pearsonr(ex["hours"], ex["marks"])[0])


def test_strength_and_p_words():
    assert _strength(0.85) == "very strong, going up"
    assert _strength(-0.65) == "strong, going down"
    assert _strength(0.4) == "medium, going up"
    assert _strength(0.399) == "medium, going up"  # shown as 0.40, so called medium
    assert _strength(-0.25) == "weak, going down"
    assert _strength(0.1) == "very weak, going up"
    assert _strength(0.0) == "no link at all"
    # the p-value sentence (W2, owner decision O7); the count of studies is the p-value rounded
    assert _p_sentence(0.031) == ("If there were truly no difference, a difference this big or bigger would turn up "
                                  "in about 3 of 100 studies like this one (p = 0.031).")
    assert _p_sentence(0.0003).endswith("in fewer than 1 in 1000 studies like this one (p = 0.0003).")
    # below p = 0.0001 the count says 1 in 10,000, as the printed p (review of chapter 14, 2026-12-16)
    assert _p_sentence(0.00001).endswith("in fewer than 1 in 10,000 studies like this one (p < 0.0001).")
    assert _p_sentence(0.0001).endswith("in fewer than 1 in 1000 studies like this one (p = 0.0001).")
    assert _p_sentence(0.000099).endswith("in fewer than 1 in 10,000 studies like this one (p < 0.0001).")
    assert _p_sentence(0.0026).endswith("in about 3 of 1000 studies like this one (p = 0.003).")
    assert _p_sentence(0.0049).endswith("in about 5 of 1000 studies like this one (p = 0.005).")
    assert _p_sentence(0.005).endswith("in about 1 of 100 studies like this one (p = 0.005).")
    assert _p_sentence(0.3) == ("If there were truly no difference, a difference this big or bigger would turn up "
                                "in about 30 of 100 studies like this one (p = 0.300). This does not show that there "
                                "is no difference.")
    assert _p_sentence(0.999, not_shown=None).endswith("in almost all of 100 studies like this one (p = 0.999).")
    assert _p_sentence(0.02, "there were truly no link", "a link this strong or stronger").startswith(
        "If there were truly no link, a link this strong or stronger would turn up in about 2 of 100")
    assert _p_clause(0.031) == "about 3 of 100 studies would show this much if there were truly none (p = 0.031)"


# ---------------------------------------------------------------- friendly errors
def test_friendly_errors(engine, gappy):
    t = make(gappy, engine)
    before = snapshot(t)
    with pytest.raises(SimplydataError, match='average_of needs a column of numbers; "name" has text'):
        t.find_average_of("name")
    with pytest.raises(SimplydataError, match='"passed" has True/False'):
        t.find_total_of("passed")
    with pytest.raises(SimplydataError, match='Did you mean "marks"'):
        t.find_average_of("mark")
    with pytest.raises(SimplydataError, match='Column "klass" not found'):
        t.find_average_of("marks", for_each_group_in="klass")
    with pytest.raises(SimplydataError, match="both"):
        t.find_average_of("marks", for_each_group_in="marks")
    with pytest.raises(SimplydataError, match="in quotes"):
        t.find_average_of("marks", for_each_group_in=3)
    with pytest.raises(SimplydataError, match="in quotes"):
        t.find_median_of(5)
    with pytest.raises(SimplydataError, match="no option called"):
        t.find_average_of("marks", for_eech="class")
    with pytest.raises(SimplydataError, match='Did you mean test_method="spearman"'):
        t.find_correlation_between("marks", "hours", test_method="spearmen")
    with pytest.raises(SimplydataError, match="two different columns"):
        t.find_correlation_between("marks", "marks")
    with pytest.raises(SimplydataError, match='"name" has text'):
        t.find_correlation_between("marks", "name")
    with pytest.raises(SimplydataError, match="one column name"):
        t.count_each(["class"])
    with pytest.raises(SimplydataError, match="Column"):
        t.count_rows(for_each_group_in="klass")
    unchanged(t, before)


def test_correlation_errors(engine):
    t = make(pd.DataFrame({"a": [1.0, 2.0, 3.0, np.nan], "b": [5.0, 5.0, 5.0, 1.0], "c": [1.0, np.nan, 2.0, 3.0]}), engine)
    with pytest.raises(SimplydataError, match='every number in "b" is the same'):
        t.find_correlation_between("a", "b")
    with pytest.raises(SimplydataError, match="at least 3 rows"):
        t.find_correlation_between("a", "c")


# ---------------------------------------------------------------- the printed sentence
def test_every_summary_prints_one_sentence(engine, gappy, capsys):
    t = make(gappy, engine)
    t.find_average_of("marks", for_each_group_in="class")
    out = capsys.readouterr().out.splitlines()
    assert out[-1] == ('The average of "marks" for each "class": A 60, B 60, C 90, (empty) 60. '
                       'The column "marks" now holds the averages.')  # D7
    t.find_median_of(["marks", "hours"])
    assert capsys.readouterr().out.splitlines()[-1] == (
        'The median of "marks" is 65 (6 values); the median of "hours" is 2.5 (8 values).')
    t.find_total_of(["marks", "hours"], for_each_group_in="class")
    assert capsys.readouterr().out.splitlines()[-1] == (
        'The total of "marks" and "hours" for each "class": a new table with 4 rows. '
        'The columns "marks" and "hours" now hold the totals.')  # D7 extended


def test_count_each_prints_a_sentence(capsys):
    make_table(sdata.get_example("fruit")).count_each("shop")
    assert capsys.readouterr().out.startswith('How many rows have each "shop" (2 different values): ')


def test_long_sentences_stop_after_a_few_groups(capsys):
    data = pd.DataFrame({"g": list(range(12)), "x": list(range(12))})
    make_table(data).find_total_of("x", for_each_group_in="g")
    out = capsys.readouterr().out
    assert out.count(",") == GROUPS_IN_SENTENCE - 1 and "and 4 more (the new table has them all)" in out


def test_sentence_numbers_are_short():
    assert _say_number(64.9074) == "64.91"
    assert _say_number(3.0) == "3"
    assert _say_number(0.004213) == "0.0042"
    assert _say_number(float("nan")) == "empty"


def test_cross_correlation_refuses_options_it_does_not_use():
    # the cross-correlation is Pearson's r at each shift, as R ccf(); other options are refused, not ignored
    sensor = sdata.table(sdata.get_example("sensor"))
    with pytest.raises(SimplydataError, match="test_method= and show="):
        sensor.find_correlation_between("signal", "vibration", rows_back=10, sorted_by="time", test_method="spearman")
    with pytest.raises(SimplydataError, match="test_method= and show="):
        sensor.find_correlation_between("signal", "vibration", rows_back=10, sorted_by="time", show="p")
    with pytest.raises(SimplydataError, match="higher="):
        sensor.find_correlation_between("signal", "vibration", rows_back=10, sorted_by="time", higher="signal")


# ---------------------------------------------------------------- final check, 2026-12-30 (each test fails on 365a97a)
def test_a_total_too_big_for_whole_numbers_is_pointed_out(engine, capsys):
    frame = pd.DataFrame({"g": ["a", "a", "a", "b"], "h": ["p", "q", "p", "q"], "v": [2 ** 62] * 3 + [5]})
    # the number is the engine's own: pandas Series.sum() and Polars Series.sum() give it too
    parent = make(frame, engine)._frame["v"].to_native().sum()
    assert make(frame, engine).find_total_of("v") == parent < 0
    said = capsys.readouterr().out
    assert 'do not use this total of "v": the true total, about 1.38e+19' in said
    assert f"{'Polars' if engine == 'polars' else 'pandas'} itself then gives a wrong number" in said
    make(frame, engine).find_total_of("v", for_each_group_in="g")
    assert "do not use this total" in capsys.readouterr().out
    make(frame, engine).find_total_of("v", for_each_group_in="g", across="h")
    assert "do not use this total" in capsys.readouterr().out
    make(frame, engine).find_percent_of_rows_where("v", for_each_group_in="g")
    assert "do not use this total" in capsys.readouterr().out
    fixed = make(frame, engine)
    fixed.add_column("v", "`v` * 1.0")  # as the note advises
    assert fixed.find_total_of("v") == 3 * 2.0 ** 62
    make({"v": [2 ** 61, 2 ** 61, -5]}, engine).find_total_of("v")
    assert "do not use this total" not in capsys.readouterr().out


def test_an_interval_with_an_infinite_value_is_not_called_too_few_values(engine, capsys):
    make({"v": [1.0, 2.0, 3.0, math.inf]}, engine).find_average_of("v", interval=95)
    said = capsys.readouterr().out
    assert "no interval: the column holds an infinite value" in said and "too few values" not in said
    make({"v": [1.0]}, engine).find_average_of("v", interval=95)
    assert "too few values for an interval" in capsys.readouterr().out


def test_a_pandas_table_with_two_columns_of_one_name_gets_plain_advice():
    frame = pd.DataFrame([[1, 2], [3, 4]], columns=["a", "a"])
    with pytest.raises(SimplydataError, match='more than one column called "a"') as error:
        make_table(frame)
    with pytest.raises(SimplydataError, match='more than one column called "a"'):
        make_table(frame, fast=True)
    exec(str(error.value).split("\n")[1].strip(), {"df": frame})  # the advice works
    assert make_table(frame).find_total_of("column 1") == 4


def mixed_groups():
    """A pandas column that holds the number 1 and the text "1" (Polars has no such column)."""
    return sdata.table(pd.DataFrame({
        "g": pd.Series([1, "1", "b"] * 6, dtype=object), "v": [1.0, 5, 9, 2, 6, 8, 3, 4, 7, 2, 5, 9, 1, 6, 8, 3, 5, 7],
        "h": ["p", "q"] * 9}))


@pytest.mark.parametrize("ask", [
    lambda t: t.count_each("h", for_each_group_in="g"),
    lambda t: t.show_rows_with_outliers("v", for_each_group_in="g"),
    lambda t: t.remove_rows_with_outliers("v", for_each_group_in="g"),
    lambda t: t.run_on_each_group(lambda rows: rows.keep_first_rows(1), for_each_group_in="g"),
    lambda t: t.check_if_any_value_in("v", is_above=4, for_each_group_in="g"),
    lambda t: t.check_if_all_values_in("v", is_above=4, for_each_group_in="g"),
    lambda t: t.find_summary_of("h", show=["joined text"], for_each_group_in="g"),
    lambda t: t.add_run_number_column("run", from_column="h", for_each_group_in="g"),
    lambda t: t.add_run_number_column("run", from_column="g"),
], ids=["count_each", "show outliers", "remove outliers", "run_on_each_group", "any", "all", "joined text",
        "run number", "run number of g"])
def test_groups_of_numbers_and_text_get_advice(ask):  # a raw TypeError or ArrowInvalid of the parent package before
    with pytest.raises(SimplydataError, match=r'"g" holds .*[\s\S]*table\.turn_into_text\("g"\)'):
        ask(mixed_groups())
    fixed = mixed_groups()
    fixed.turn_into_text("g")  # as the advice says
    ask(fixed)


def test_a_mixed_column_that_is_not_used_does_not_stop_a_word():
    joined = mixed_groups().find_summary_of("h", show=["joined text"])
    assert joined.as_pandas()["joined text"].tolist() == ["; ".join(["p", "q"] * 9)]
    runs = mixed_groups().add_run_number_column("run", from_column="h")
    assert runs.as_pandas()["run"].tolist() == list(range(18))  # Polars rle_id(): every value differs from the last


def test_running_totals_too_big_for_whole_numbers_are_pointed_out(engine, capsys):
    frame = pd.DataFrame({"g": ["a", "a", "a", "b"], "v": [2 ** 62] * 3 + [5]})
    table = make(frame, engine)
    table.add_running_column("so_far", from_column="v")
    # the numbers are the engine's own: pandas cumsum() and Polars cum_sum() give them too
    native = make(frame, engine)._frame["v"].to_native()
    parent = native.cum_sum() if engine == "polars" else native.cumsum()
    assert table._frame["so_far"].to_list() == parent.to_list()
    said = capsys.readouterr().out
    assert 'do not use this running total of "v": the true running total, about 1.38e+19' in said
    assert "(3 of the running totals are wrong in this way)" in said
    make(frame, engine).add_running_column("so_far", from_column="v", for_each_group_in="g")
    assert "(2 of the running totals are wrong in this way)" in capsys.readouterr().out
    make(frame, engine).add_running_column("so_far", from_column="v", show="product", for_each_group_in="g")
    assert 'do not use this running product of "v"' in capsys.readouterr().out
    fixed = make(frame, engine)
    fixed.add_column("v", "`v` * 1.0")  # as the note advises
    fixed.add_running_column("so_far", from_column="v")
    assert fixed._frame["so_far"].to_list()[2] == 3 * 2.0 ** 62
    make({"v": [2 ** 61, None, 2 ** 61, -5]}, engine).add_running_column("so_far", from_column="v")
    make(frame, engine).add_running_column("so_far", from_column="v", show="biggest")
    assert "do not use" not in capsys.readouterr().out


def test_totals_too_big_in_a_summary_a_condition_and_a_total_row_are_pointed_out(engine, capsys):
    frame = pd.DataFrame({"g": ["a", "a", "a", "b"], "h": ["p", "q", "r", "q"], "v": [2 ** 62] * 3 + [5]})
    note = 'do not use this total of "v": the true total, about 1.38e+19'
    got = make(frame, engine).find_summary_of("v", show=["total"], for_each_group_in="g")
    native = make(frame, engine)._frame["v"].to_native()
    assert got._frame["total"].to_list() == [native[:3].sum(), 5]  # the engine's own number
    assert note in capsys.readouterr().out
    make(frame, engine).find_summary_of("v", show=["total", "average"])
    assert note in capsys.readouterr().out
    make(frame, engine).find_summary_of(show={"v": ["total"]}, for_each_group_in="g")
    assert note in capsys.readouterr().out
    make(frame, engine).keep_groups_where("total(v) > 0", for_each_group_in="g")
    assert note in capsys.readouterr().out
    make(frame, engine).find_total_of("v", for_each_group_in="g", across="h", with_totals=True)
    assert capsys.readouterr().out.count("do not use this total") == 1  # the cells fit, the total row does not
    make(frame, engine).find_summary_of("v", show=["average", "biggest"], for_each_group_in="g")
    make({"v": [2 ** 61, 2 ** 61, -5]}, engine).find_summary_of("v", show=["total"])
    assert "do not use" not in capsys.readouterr().out


SAME_LABEL = {
    "count_each": lambda t: t.count_each("g"),
    "count_each of two": lambda t: t.count_each(["g", "k"]),
    "find_most_common_of": lambda t: t.find_most_common_of("g"),
    "interval": lambda t: t.find_average_of("v", for_each_group_in="g", interval=95),
    "weights": lambda t: t.find_average_of("v", for_each_group_in="g", weights="w"),
    "percentile": lambda t: t.find_percentile_of("v", 40, for_each_group_in="g", weights="w"),
    "across": lambda t: t.find_average_of("v", for_each_group_in="k", across="g"),
    "two groups": lambda t: t.find_average_of("v", for_each_group_in=["k", "g"]),
    "fit_line": lambda t: t.fit_line(x="w", y="v", for_each_group_in="g"),
    "fit_curve": lambda t: t.fit_curve(x="w", y="v", of_degree=2, for_each_group_in="g"),
    "fit_formula": lambda t: t.fit_formula("v = a + b * w", for_each_group_in="g"),
    "fit_distribution_to": lambda t: t.fit_distribution_to("v", "normal", for_each_group_in="g"),
    "compare_distributions_for": lambda t: t.compare_distributions_for("v", for_each_group_in="g"),
    "distances": lambda t: t.compare_distributions_for("v", for_each_group_in="g", show="energy distance"),
    "compare_shape_to": lambda t: t.compare_shape_to("v", "normal", for_each_group_in="g"),
    "find_trend_of": lambda t: t.find_trend_of("v", sorted_by="w", for_each_group_in="g"),
    "find_change_points_in": lambda t: t.find_change_points_in("v", sorted_by="w", for_each_group_in="g"),
    "find_autocorrelation_of": lambda t: t.find_autocorrelation_of("v", sorted_by="w", for_each_group_in="g"),
    "check_steady_over_time": lambda t: t.check_steady_over_time("v", sorted_by="w", for_each_group_in="g"),
}


@pytest.mark.parametrize("word", SAME_LABEL)
def test_groups_that_are_written_the_same_way_are_said_once(word, capsys, needs_r):
    rng = np.random.default_rng(1)
    names = {"mixed": [1, "1"] * 15 + [2] * 15, "apart": ["one", "text"] * 15 + ["two"] * 15}
    base = {"v": np.abs(rng.normal(size=45)) + 1, "w": np.arange(1.0, 46.0), "k": ["o", "p", "q"] * 15}
    said, numbers = {}, {}
    for kind, g in names.items():
        table = make_table(pd.DataFrame({**base, "g": pd.Series(g, dtype=object)}))
        out = SAME_LABEL[word](table)
        said[kind] = capsys.readouterr().out.count('"g" holds different values that are written the same way')
        if hasattr(out, "as_pandas"):
            numbers[kind] = np.sort(out.as_pandas().drop(columns="g", errors="ignore").select_dtypes("number").sum().to_numpy())
    assert said == {"mixed": 1, "apart": 0}
    if numbers:
        assert numbers["mixed"] == pytest.approx(numbers["apart"], rel=1e-9)  # both groups stay, with their own numbers


def test_profiles_of_groups_written_the_same_way_are_not_merged(needs_r):  # R saw 2 groups, not 3
    table = make_table(pd.DataFrame({"a": np.arange(9.0) + 1, "b": np.arange(9.0)[::-1] + 1,
                                     "g": pd.Series([1, "1", 2] * 3, dtype=object)}))
    for more in ({}, {"test_method": "anosim"}, {"show": "contributions"}):
        with pytest.raises(SimplydataError, match=r'table.turn_into_text\("g"\)'):
            table.compare_profiles_of(["a", "b"], for_each_group_in="g", permutations=99, **more)
