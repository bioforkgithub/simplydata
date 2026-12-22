"""Old word names stopped working in version 0.3.0: they stop with the word to use now. Old option names stopped
working in version 0.4.0: they stop with the option to use now, and so do the old option values (where="upper
left" is now where="top left").

The conftest resets the notes before each test, so each test starts like a new session.
"""

import re

import matplotlib.pyplot as plt
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._errors import MissingWordError, SimplydataTypeError

NOTE_END = "The old name will stop working in a later version."


def stopped(old, new):
    """The message of an old word name, as a pattern for pytest.raises(match=)."""
    return re.escape(f".{old}() is now called .{new}() (the old name stopped working in version 0.3.0).")


def option_stopped(old, new, many=False):
    """The message of an old option name (it stopped working in version 0.4.0), as a pattern for match=."""
    return re.escape(f"{old} {'are' if many else 'is'} now called {new} "
                     f"(the old name{'s' if many else ''} stopped working in version 0.4.0).")


@pytest.fixture
def gappy():
    return pd.DataFrame({"name": ["a", "b", "c"], "marks": [50.0, None, 70.0]})


def notes(out):
    return [line for line in out.splitlines() if line.endswith(NOTE_END)]


# ---------------------------------------------------------------- table words
@pytest.mark.parametrize("old, new, call", [
    ("show_first", "show_first_rows", lambda t: t.show_first(2)),
    ("show_last", "show_last_rows", lambda t: t.show_last(2)),
    ("count_empty", "count_empty_cells_in", lambda t: t.count_empty()),
    ("remove_empty_rows", "remove_rows_with_empty_cells_in", lambda t: t.remove_empty_rows("marks")),
    ("fill_empty", "fill_empty_cells_in", lambda t: t.fill_empty("marks", with_value=0)),
])
def test_old_table_words_stop_with_the_new_name(old, new, call, gappy, capsys):
    a = sdata.table(gappy)
    with pytest.raises(MissingWordError, match=stopped(old, new)):
        call(a)
    assert notes(capsys.readouterr().out) == []  # no note: the old name stops
    assert a._history == [] and a._frame.to_pandas().equals(sdata.table(gappy)._frame.to_pandas())  # unchanged
    getattr(sdata.table(gappy), new)  # the new word exists


def test_old_done_stops_with_as_pandas(gappy, capsys):
    with pytest.raises(MissingWordError, match=stopped("done", "as_pandas")):
        sdata.table(gappy).done()
    assert notes(capsys.readouterr().out) == []
    pytest.importorskip("polars")
    with pytest.raises(MissingWordError, match=stopped("done", "as_pandas")):
        sdata.table(gappy, fast=True).done()


def test_as_pandas_and_as_polars(gappy):
    t = sdata.table(gappy)
    assert isinstance(t.as_pandas(), pd.DataFrame)
    pl = pytest.importorskip("polars")
    assert isinstance(t.as_polars(), pl.DataFrame)
    fast = sdata.table(gappy, fast=True)
    assert isinstance(fast.as_pandas(), pd.DataFrame) and isinstance(fast.as_polars(), pl.DataFrame)


def test_as_polars_gives_a_polars_table(gappy):
    # Polars is installed with simplydata (since the tables phase), so as_polars() always works
    import polars as pl

    assert isinstance(sdata.table(gappy).as_polars(), pl.DataFrame)


def test_unknown_word_is_still_an_error(gappy):
    with pytest.raises(AttributeError, match="no step called"):
        sdata.table(gappy).show_firsts()
    assert not hasattr(sdata.table(gappy), "show_firsts")


# ---------------------------------------------------------------- chart words and options
def test_old_chart_words_stop_with_the_new_name(marks, capsys):
    boxes = sdata.chart(marks).draw_boxes(x="class", y="marks")
    with pytest.raises(MissingWordError, match=stopped("all_points", "draw_all_dots")):
        boxes.all_points(x="class", y="marks")
    heatmap = sdata.chart(marks).draw_heatmap(x="test", y="name", value="marks")
    with pytest.raises(MissingWordError, match=stopped("colour_bar_label", "label_colour_bar")):
        heatmap.colour_bar_label("Marks")
    with pytest.raises(MissingWordError, match=stopped("color_bar_label", "label_colour_bar")):
        heatmap.color_bar_label("Marks")
    dots = sdata.chart(marks).draw_dots(x="height", y="marks")
    with pytest.raises(MissingWordError, match=stopped("one_per", "draw_one_chart_for_each_group_in")):
        dots.one_per(row="class", column="test")
    assert notes(capsys.readouterr().out) == []
    # the new words do the same jobs
    chart = sdata.chart(marks).draw_boxes(x="class", y="marks").draw_all_dots(x="class", y="marks")
    assert [s.name for s in chart._steps][-1] == "all_dots"
    c = sdata.chart(marks).draw_heatmap(x="test", y="name", value="marks").label_colour_bar("Marks")
    assert c._render()  # draws
    one = sdata.chart(marks).draw_dots(x="height", y="marks").draw_one_chart_for_each_group_in(down="class",
                                                                                               across="test")
    assert len(one._render().axes) == 2 * 3
    for old, new in (("row", "down"), ("column", "across")):  # the old options stop with the new name (0.4.0)
        with pytest.raises(SimplydataTypeError, match=option_stopped(f"{old}=", f"{new}=")):
            sdata.chart(marks).draw_dots(x="height", y="marks").draw_one_chart_for_each_group_in(**{old: "class"})
    assert notes(capsys.readouterr().out) == []
    plt.close("all")


def test_old_options_stop_with_the_new_name(marks, tmp_path, capsys):
    """simplydata 0.3.0 ran each of these calls with a note; since 0.4.0 each stops and names the new option."""
    with pytest.raises(SimplydataTypeError, match=option_stopped("band=", "with_confidence_band=")):
        sdata.chart(marks).draw_dots(x="height", y="marks").fit_line(band=True)
    weather = pd.DataFrame({"month": ["Jan", "Feb", "Mar"], "temp": [2, 4, 8], "rain": [50, 40, 30]})
    with pytest.raises(SimplydataTypeError, match=option_stopped("chart=", "drawn_as=")):
        sdata.chart(weather).draw_lines(x="month", y="temp").add_second_y("rain", chart="bars")
    a = sdata.chart(marks).draw_bars(x="name", y="marks")
    with pytest.raises(SimplydataTypeError, match=option_stopped("columns=", "per_row=")):
        sdata.put_in_rows_and_columns(a, a, a, columns=3)
    with pytest.raises(SimplydataTypeError, match=option_stopped("columns=", "per_row=")):
        sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("class", columns=1)
    marks.to_csv(tmp_path / "m.csv", index=False)
    with pytest.raises(SimplydataTypeError, match=option_stopped("big_data=", "fast=")):
        sdata.table(tmp_path / "m.csv", big_data=True)
    with pytest.raises(SimplydataTypeError, match=option_stopped("big_data=", "fast=")):
        sdata.chart(tmp_path / "m.csv", big_data=True)
    assert notes(capsys.readouterr().out) == []  # no note: the old names stop
    # the new names do the same jobs
    second = sdata.chart(weather).draw_lines(x="month", y="temp").add_second_y("rain", drawn_as="bars")
    assert second._steps[-1].kwargs["drawn_as"] == "bars"
    assert sdata.put_in_rows_and_columns(a, a, a, per_row=3)._columns == 3
    assert sdata.chart(marks).draw_bars(x="name", y="marks").draw_one_chart_for_each_group_in("class", per_row=1)._settings["split"]["columns"] == 1
    pytest.importorskip("polars")
    assert sdata.table(tmp_path / "m.csv", fast=True)._engine == "Polars"
    plt.close("all")


def test_old_and_new_option_together_stops_with_the_new_name(marks):
    with pytest.raises(SimplydataTypeError, match=option_stopped("band=", "with_confidence_band=")):
        sdata.chart(marks).draw_dots(x="height", y="marks").fit_line(band=True, with_confidence_band=True)


def test_old_zoom_box_options(marks, capsys):
    base = sdata.chart(marks).draw_dots(x="height", y="marks")
    with pytest.raises(SimplydataTypeError, match=option_stopped("x_from= and x_to=", "x_between=", many=True)):
        base.add_zoom_box(x_from=140, x_to=160, y_from=40, y_to=80)
    with pytest.raises(SimplydataTypeError, match=option_stopped("y_from= and y_to=", "y_between=", many=True)):
        base.add_zoom_box(x_between=[140, 160], y_from=40, y_to=80)
    for old, new in (("upper left", "top left"), ("upper right", "top right"), ("lower left", "bottom left"),
                     ("lower right", "bottom right")):  # the old values of where= stopped working in version 0.4.0
        with pytest.raises(SimplydataTypeError, match=re.escape(
                f'where="{old}" is now called where="{new}" (the old name stopped working in version 0.4.0).')):
            base.add_zoom_box(x_between=[140, 160], y_between=[40, 80], where=old)
    chart = base.add_zoom_box(x_between=[140, 160], y_between=[40, 80], where="top left")
    step = chart._steps[-1]
    assert step.kwargs["x_between"] == (140, 160) and step.kwargs["y_between"] == (40, 80)
    assert step.kwargs["where"] == "top left"
    assert notes(capsys.readouterr().out) == []
    chart._render()
    plt.close("all")


# ---------------------------------------------------------------- new words
def test_show_legend_brings_the_legend_back(marks):
    chart = sdata.chart(marks).draw_lines(x="test", y="marks", colour="class").hide_legend()
    assert not chart._render().legends and chart._render().axes[0].get_legend() is None
    chart.show_legend()
    fig = chart._render()
    assert fig.legends or fig.axes[0].get_legend() is not None
    plt.close("all")


@pytest.mark.parametrize("long, short", [("standard deviation", "sd"), ("standard error", "se"),
                                         ("confidence interval", "ci")])
def test_long_error_names_are_the_same_as_short(marks, long, short, capsys):
    a = sdata.chart(marks).draw_bars(x="class", y="marks", error=long)
    b = sdata.chart(marks).draw_bars(x="class", y="marks", error=short)
    assert a._steps[-1].kwargs["error"] == b._steps[-1].kwargs["error"] == short
    out = capsys.readouterr().out.splitlines()
    assert out[0] == out[1] and out[0].startswith("Error bars: the ")  # says which one was drawn
    assert notes("\n".join(out)) == []  # short forms are standard abbreviations: no note
    e = sdata.chart(marks).draw_dots(x="test", y="marks").draw_error_bars(long.title())  # any capitals work
    assert e._steps[-1].kwargs["kind"] == short
    plt.close("all")


def test_error_choice_lists_the_long_names(marks):
    with pytest.raises(SimplydataError, match='You can use: "standard deviation", "standard error", '
                                              '"confidence interval"'):
        sdata.chart(marks).draw_bars(x="class", y="marks", error="spread")


@pytest.mark.parametrize("show, how", [("smallest", min), ("biggest", max)])
def test_show_takes_every_measure_name(marks, show, how):
    fig = sdata.chart(marks).draw_bars(x="class", y="marks", show=show)._render()
    heights = sorted(p.get_height() for p in fig.axes[0].patches)
    want = sorted(marks.groupby("class")["marks"].agg(how))
    assert heights == pytest.approx(want)
    sd = sdata.chart(marks).draw_bars(x="class", y="marks", show="standard deviation")._render()
    got = sorted(p.get_height() for p in sd.axes[0].patches)
    assert got == pytest.approx(sorted(marks.groupby("class")["marks"].std()))
    plt.close("all")


# ---------------------------------------------------------------- numbers
def test_old_number_words_stop_with_the_new_name(capsys):
    nums = sdata.number_list([3, None, 5])
    with pytest.raises(MissingWordError, match=stopped("count_empty", "count_empty_numbers")):
        nums.count_empty()
    with pytest.raises(MissingWordError, match=stopped("done", "as_numpy")):
        nums.done()
    with pytest.raises(MissingWordError, match=stopped("fill_empty", "fill_empty_numbers")):
        nums.fill_empty(with_value=0)
    with pytest.raises(MissingWordError, match=stopped("show_first", "show_first_numbers")):
        nums.show_first(2)
    with pytest.raises(MissingWordError, match=stopped("show_last", "show_last_rows")):
        sdata.number_grid([[1, 2], [3, 4]]).show_last(1)
    assert notes(capsys.readouterr().out) == []
    assert nums.count_empty_numbers() == 1 and nums.as_numpy().tolist()[0] == 3  # the new words


# ---------------------------------------------------------------- every old word name in every map
def _every_old_word():
    """(object, old, the name shown now) for every old word name in every map: these maps are kept as data
    (sdata.help reads them), but none of their old names runs any more."""
    from simplydata.distributions import Distribution
    from simplydata.systems import OLD_WORDS as SYSTEM_OLD_WORDS

    maps = {"sdata": sdata._OLD_WORDS, "chart": sdata.Chart._OLD_WORDS, "table": sdata.Table._OLD_WORDS,
            "numbers": sdata.Numbers._OLD_WORDS, "grid": sdata.NumberGrid._OLD_WORDS,
            "distribution": Distribution._OLD_WORDS, "system": SYSTEM_OLD_WORDS}
    return [(kind, old, new[0] if isinstance(new, tuple) else new)
            for kind, words in maps.items() for old, new in words.items()]


EVERY_OLD_WORD = _every_old_word()


def test_every_old_word_is_counted():
    assert len(EVERY_OLD_WORD) >= 238 and len({(kind, old) for kind, old, _ in EVERY_OLD_WORD}) == len(EVERY_OLD_WORD)


@pytest.mark.parametrize("kind, old, new", EVERY_OLD_WORD)
def test_every_old_word_name_stops_with_the_new_name(kind, old, new, marks, capsys):
    thing = {"sdata": lambda: sdata, "chart": lambda: sdata.chart(marks), "table": lambda: sdata.table(marks),
             "numbers": lambda: sdata.number_list([3, 1, 2]), "grid": lambda: sdata.number_grid([[1, 2], [3, 4]]),
             "distribution": lambda: sdata.distribution("normal"),
             "system": lambda: sdata.system(numerator=[1], denominator=[1, 2, 5])}[kind]()
    prefix = "sdata." if kind == "sdata" else "."
    with pytest.raises(MissingWordError, match=re.escape(
            f"{prefix}{old}() is now called {prefix}{new}() (the old name stopped working in version 0.3.0).")):
        getattr(thing, old)()  # sdata.words and sdata.numbers stop when called; the others when looked up
    assert callable(getattr(thing, new))  # the word it names is there
    assert "Note:" not in capsys.readouterr().out


@pytest.mark.parametrize("kind, old, new", EVERY_OLD_WORD)
def test_every_old_word_name_shows_no_python_guess_of_its_own(kind, old, new, marks, capsys):
    """Python adds "Did you mean: 'x'?" to an AttributeError it can guess for (the traceback module, so pytest,
    IPython, Jupyter and the 3.13 display), which gave "...0.3.0).. Did you mean: 'compare_average_to'?". The
    message already names the word to use, so Python adds nothing."""
    import traceback

    thing = {"sdata": lambda: sdata, "chart": lambda: sdata.chart(marks), "table": lambda: sdata.table(marks),
             "numbers": lambda: sdata.number_list([3, 1, 2]), "grid": lambda: sdata.number_grid([[1, 2], [3, 4]]),
             "distribution": lambda: sdata.distribution("normal"),
             "system": lambda: sdata.system(numerator=[1], denominator=[1, 2, 5])}[kind]()
    with pytest.raises(MissingWordError) as stop:
        getattr(thing, old)()
    shown = "".join(traceback.format_exception(type(stop.value), stop.value, stop.value.__traceback__))
    assert "(the old name stopped working in version 0.3.0)." in shown
    assert "Did you mean" not in shown and ".." not in shown.splitlines()[-1]


# ---------------------------------------------------------------- old option names (stopped in version 0.4.0)
def _every_old_option():
    """(word, function, old option, new option) for every renamed= of @friendly, as sdata.help() lists them. An old
    name that the spelling rule turns into an option of the word (color= is colour=) is no old name: it works."""
    import inspect

    from simplydata import learn
    from simplydata._errors import SPELLINGS

    found = []
    for key, func in learn._words_with_options():
        renamed = getattr(func, "_renamed_options", None) or {}
        params = inspect.signature(func).parameters if renamed else {}
        for old, new in renamed.items():
            if SPELLINGS.get(old) in params:
                continue
            found.append((key, func, old, new))
    return found


def test_every_old_option_name_stops_with_the_new_name(capsys):
    """simplydata 0.3.0 ran every one of these with a note ("method=" is now called "test_method="); since 0.4.0
    each stops before the word runs, with the option to use now."""
    import inspect

    every = _every_old_option()
    assert len(every) > 400  # the 445 renamed options of 0.3.0, less the 2 color= that are a spelling
    wrong = []
    for key, func, old, new in every:
        if isinstance(new, tuple):  # an old switch: bayesian=True is now test_method="bayesian"
            name, values = new
            said = f'{old}=True is now called {name}="{values[True]}"'
            given = True
        else:
            said, given = f"{old}= is now called {new}=", 1
        args = (object(),) if "self" in inspect.signature(func).parameters else ()  # it stops before self is used
        try:
            func(*args, **{old: given})
        except SimplydataTypeError as stop:
            if str(stop).splitlines()[0] != f"{said} (the old name stopped working in version 0.4.0).":
                wrong.append((key, old, str(stop)))
        except Exception as other:  # noqa: BLE001 - any other stop is wrong too
            wrong.append((key, old, f"{type(other).__name__}: {other}"))
        else:
            wrong.append((key, old, "it ran"))
    assert wrong == []
    assert notes(capsys.readouterr().out) == []  # no note: the old names stop


@pytest.mark.parametrize("given, said", [
    ({"bayesian": True}, 'bayesian=True is now called test_method="bayesian"'),
    ({"bayesian": False}, "bayesian= is now called test_method="),
])
def test_an_old_switch_stops_with_the_new_option(marks, given, said):
    with pytest.raises(SimplydataTypeError, match=re.escape(f"{said} (the old name stopped working in version 0.4.0).")):
        sdata.table(marks).compare_averages_of("marks", for_each_group_in="class", **given)


def test_old_hand_made_options_stop_with_the_new_name():
    """The old options a word reads itself (not through renamed=): first= and second=, y= and against=."""
    two = sdata.table(sdata.get_example("marks")).keep_rows_where("class", is_one_of=["A", "B"])
    with pytest.raises(SimplydataTypeError, match=re.escape(
            'first= and second= are now the two columns, given first: table.compare_correlations("hours", "marks", '
            '...) (the old names stopped working in version 0.4.0).')):
        two.compare_correlations(first="hours", second="marks", for_each_group_in="class")
    sensor = pd.DataFrame({"time": range(30), "signal": [i % 5 for i in range(30)], "vibration": [i % 7 for i in range(30)]})
    for old, place in (("y", "first"), ("against", "second")):
        with pytest.raises(SimplydataTypeError, match=re.escape(
                f"{old}= is now the {place} column: chart.draw_cross_correlation_bars(\"signal\", \"vibration\", "
                'sorted_by="time") (the old name stopped working in version 0.4.0).')):
            sdata.chart(sensor).draw_cross_correlation_bars(sorted_by="time", **{old: "signal"})
    plt.close("all")
