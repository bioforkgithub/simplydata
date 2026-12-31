"""matplotlib gallery, batches 3 and 4 (names approved by Manish 2026-11-29; design_evidence_private/
mpl_batches_3_4_names_2026-11-29.md): axis lines and ticks, text and legend, looks, output and page layout. The new
options of the chart types (boxes, histograms, violins, dots, polar charts, pies, patterns) are tested in
tests/test_mpl_gallery_batch_4_charts.py.

Each test draws one job of a gallery example with simplydata words and checks the drawn matplotlib objects (data, not
pixels) against what matplotlib itself gives for the same job. Every test of a new option or word fails on the code
before these batches (the option or word did not exist). The tests of the behaviour changes with no new name fail on
that code too, each in the way its docstring says, except test_symmetric_log_and_other_scales_already_work, which
checks a job that already worked (the audit counted it as missing).
"""

from __future__ import annotations

import io
import shutil

import matplotlib
import numpy as np
import pandas as pd
import pytest
from matplotlib import dates as mdates
from matplotlib import ticker
from matplotlib.figure import Figure

import simplydata as sdata
from simplydata import SimplydataError


@pytest.fixture
def curve():
    x = np.linspace(-3, 3, 61)
    return pd.DataFrame({"x": x, "y": x ** 3 - 3 * x})


@pytest.fixture
def weather():
    return sdata.get_example("weather").as_pandas()


@pytest.fixture
def days():
    return pd.DataFrame({"date": pd.date_range("2026-01-01", periods=200), "v": np.arange(200.0)})


def laid_out(fig):
    """Draw the figure once, so constrained layout has placed everything."""
    fig.savefig(io.BytesIO(), format="png", dpi=50)
    return fig


def lines_of(chart, x="x", y="y"):
    return sdata.chart(chart).draw_lines(x=x, y=y)


# ====================================================================== Q: looks
def test_matplotlib_style_sheets_by_their_names(curve):
    """Style sheets reference / ggplot / FiveThirtyEight ...: use_style takes matplotlib's own style names. On the old
    code use_style("ggplot") stopped with 'does not know name="ggplot"'."""
    import matplotlib.style

    from simplydata import _style

    for name in ("ggplot", "fivethirtyeight", "bmh", "Solarize_Light2", "petroff10"):
        chart = lines_of(curve).use_style(name)
        rc = _style.rc_for(chart._settings)
        for key, value in matplotlib.style.library[name].items():
            # the file settings stay simplydata's under every style (test_style_sheets_keep_simplydatas_file_settings)
            assert rc[key] == (_style._BASE[key] if key in _style._OUTPUT_KEYS else value), (name, key)
    fig = lines_of(curve).use_style("solarize_light2")._render()  # any capitals
    assert matplotlib.colors.to_hex(fig.axes[0].get_facecolor()) == \
        matplotlib.colors.to_hex(matplotlib.style.library["Solarize_Light2"]["axes.facecolor"])
    # the line takes the style's first colour
    ggplot = lines_of(curve).use_style("ggplot")._render().axes[0].lines[0]
    first = matplotlib.style.library["ggplot"]["axes.prop_cycle"].by_key()["color"][0]
    assert matplotlib.colors.to_hex(ggplot.get_color()) == matplotlib.colors.to_hex(first)
    # simplydata's own looks stay first, and keep real text in saved files
    assert _style.rc_for({"style": "ggplot"})["pdf.fonttype"] == 42
    with pytest.raises(SimplydataError, match="ggplot"):
        lines_of(curve).use_style("ggplott")


def test_hand_drawn_look(curve):
    """XKCD: use_style("hand drawn") is pyplot.xkcd(); "xkcd" means the same."""
    import matplotlib.pyplot as plt

    from simplydata import _style

    with matplotlib.rc_context():
        matplotlib.rcdefaults()
        with plt.xkcd():
            want = dict(matplotlib.rcParams)
    for name in ("hand drawn", "xkcd", "Hand Drawn", "XKCD"):
        chart = lines_of(curve).use_style(name)
        assert chart._settings["style"] == "hand drawn"
        rc = _style.rc_for(chart._settings)
        for key in ("path.sketch", "axes.linewidth", "font.family", "axes.unicode_minus"):
            assert rc[key] == want[key], key
    assert lines_of(curve).use_style("xkcd")._render() is not None
    # only the approved names ("hand drawn" and its other name "xkcd"): spellings nobody approved are not taken
    for name in ("hand-drawn", "handdrawn"):
        with pytest.raises(SimplydataError, match="hand drawn"):
            lines_of(curve).use_style(name)


def test_font_size_under_a_style_sheet_is_scaled_once(curve):
    """Regression (review of batches 3-4): use_font_size() under a matplotlib style sheet scaled font.size first, then
    read the sizes written as parts of it ("large", "medium") against the scaled size and scaled them again, so
    use_style("ggplot").use_font_size(20) gave tick numbers of 40 and axis names of 48. Each size keeps its part of
    font.size, as on simplydata's own looks."""
    import matplotlib.style
    from matplotlib.font_manager import font_scalings

    from simplydata import _style

    sheet = matplotlib.style.library["ggplot"]
    base = float(sheet.get("font.size", matplotlib.rcParamsDefault["font.size"]))

    def points(key):
        value = sheet.get(key, matplotlib.rcParamsDefault[key])
        return font_scalings[value] * base if isinstance(value, str) else float(value)

    rc = _style.rc_for(lines_of(curve).use_style("ggplot").use_font_size(20)._settings)
    for key in ("font.size", "axes.titlesize", "axes.labelsize", "xtick.labelsize", "ytick.labelsize",
                "legend.fontsize"):
        assert rc[key] == pytest.approx(points(key) * 20 / base), key
    assert rc["xtick.labelsize"] == pytest.approx(20) and rc["axes.labelsize"] == pytest.approx(24)
    ax = laid_out(lines_of(curve).use_style("ggplot").use_font_size(20)._render()).axes[0]
    assert ax.xaxis.get_ticklabels()[0].get_fontsize() == pytest.approx(20)
    assert ax.xaxis.label.get_fontsize() == pytest.approx(24)
    # the same rule as simplydata's own look: every size times 20 / font.size
    paper = _style.rc_for(lines_of(curve).use_font_size(20)._settings)
    plain = _style.rc_for(lines_of(curve)._settings)
    for key in ("xtick.labelsize", "axes.labelsize"):
        assert paper[key] == pytest.approx(_style._points(plain, key) * 20 / plain["font.size"]), key
    hand = _style.rc_for(lines_of(curve).use_style("hand drawn").use_font_size(20)._settings)
    assert hand["font.size"] == pytest.approx(20) and hand["xtick.labelsize"] <= 20


def test_style_sheets_keep_simplydatas_file_settings(curve, tmp_path):
    """Regression (review of batches 3-4): "classic" and "fivethirtyeight" set pdf.fonttype, ps.fonttype,
    svg.fonttype and savefig.bbox themselves and won over simplydata's (real text in saved files, a page trimmed to
    what is drawn): "classic" saved .pdf text as Type 3 shapes."""
    from simplydata import _style

    for name in ("classic", "fivethirtyeight", "ggplot", "hand drawn"):
        rc = _style.rc_for(lines_of(curve).use_style(name)._settings)
        for key in _style._OUTPUT_KEYS:
            assert rc[key] == _style._BASE[key], (name, key)
    path = tmp_path / "classic.pdf"
    lines_of(curve).use_style("classic").save(path)
    data = path.read_bytes()
    assert b"/Font" in data and b"/Type3" not in data  # real fonts (pdf.fonttype 42), not Type 3 shapes


def test_colours_from_matplotlibs_colour_lists(weather):
    """Petroff style sheets: from_colour_list="petroff10" takes matplotlib.color_sequences["petroff10"]."""
    chart = sdata.chart(weather).draw_lines(x="month_number", y="temperature", colour="city")
    chart.use_colours(how_many=10, from_colour_list="petroff10")
    drawn = [matplotlib.colors.to_hex(line.get_color()) for line in chart._render().axes[0].lines
             if not line.get_label().startswith("_")]
    want = [matplotlib.colors.to_hex(c) for c in matplotlib.color_sequences["petroff10"]]
    assert drawn and drawn == want[:len(drawn)]
    with pytest.raises(SimplydataError, match="leave out the colour names"):
        sdata.chart(weather).use_colours("red", from_colour_list="petroff10")
    with pytest.raises(SimplydataError, match="from 1 to 10"):
        sdata.chart(weather).use_colours(how_many=11, from_colour_list="petroff10")


# ====================================================================== P: text and legend
def test_font_from_a_file(curve):
    """Using ttf font files: use_font takes a .ttf file. On the old code it stopped ('cannot find the font')."""
    from matplotlib import font_manager

    path = f"{matplotlib.get_data_path()}/fonts/ttf/DejaVuSerif.ttf"
    chart = lines_of(curve).write_title_on_top("Serif title").use_font(path)
    assert chart._settings["font_name"] == font_manager.FontProperties(fname=path).get_name() == "DejaVu Serif"
    tick = chart._render().axes[0].get_xticklabels()[0]
    assert str(font_manager.findfont(tick.get_fontproperties())).endswith("DejaVuSerif.ttf")
    with pytest.raises(SimplydataError, match="cannot find the font file"):
        lines_of(curve).use_font("no/such/font.ttf")


def test_all_text_set_by_latex(curve, monkeypatch):
    """Render math equations using TeX: use_font("LaTeX") is rcParams["text.usetex"] = True; with no LaTeX on the
    computer it says so plainly."""
    from simplydata import _style

    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises(SimplydataError, match="LaTeX is not installed"):
        lines_of(curve).use_font("LaTeX")
    monkeypatch.setattr(shutil, "which", lambda name: f"/usr/bin/{name}")
    chart = lines_of(curve).use_font("latex")
    assert _style.rc_for(chart._settings)["text.usetex"] is True
    chart.use_font("serif")  # another font takes LaTeX away again
    assert "text.usetex" not in _style.rc_for(chart._settings)


def _line_widths(text, size, weight="normal"):
    from simplydata.words.text import _text_width

    prop = matplotlib.font_manager.FontProperties(size=size, weight=weight)
    return [_text_width(line, prop) for line in text.split("\n")]


def test_long_title_caption_and_note_wrap(curve):
    """Auto-wrap text: text wider than the chart goes onto more lines. On the old code the title stayed one line and
    ran off the page."""
    long = "Monthly rain at the six stations along the coast, from the first of January 2020 to the end of 2026"
    chart = lines_of(curve).write_title_on_top(long).write_caption_at_bottom(long + " " + long)
    chart.write_note(long, x=0, y=0)
    fig = chart._render()
    ax = fig.axes[0]
    room = fig.get_figwidth() * 72
    title = ax.get_title()
    assert "\n" in title and title.replace("\n", " ") == long
    size, weight = matplotlib.rcParams["axes.titlesize"], "bold"
    with matplotlib.rc_context({"axes.titlesize": 14}):
        assert max(_line_widths(title, 14, weight)) <= room
    notes = [t for t in ax.texts if getattr(t, "simplydata_part", "") == "note"]
    captions = [t for t in ax.texts if getattr(t, "simplydata_part", "") == "caption"]
    assert "\n" in notes[0].get_text() and "\n" in captions[0].get_text()
    assert size  # (the title size of the paper style)
    short = lines_of(curve).write_title_on_top("Rain")._render().axes[0].get_title()
    assert short == "Rain"  # a title that fits does not change
    page = sdata.put_side_by_side(lines_of(curve), lines_of(curve)).write_title_on_top(long + " " + long)
    assert "\n" in page._render()._suptitle.get_text()


def test_title_and_axis_names_at_the_ends(curve):
    """Title positioning / Axis label position: where= is matplotlib's loc=."""
    fig = lines_of(curve).write_title_on_top("Rain", where="left").label_x("Time (s)", where="right") \
        .label_y("Height", where="top")._render()
    ax = fig.axes[0]
    own = Figure().add_subplot()
    own.set_title("Rain", loc="left")
    own.set_xlabel("Time (s)", loc="right")
    own.set_ylabel("Height", loc="top")
    assert ax._left_title.get_text() == own._left_title.get_text() == "Rain" and ax.title.get_text() == ""
    for mine, theirs in ((ax.xaxis.label, own.xaxis.label), (ax.yaxis.label, own.yaxis.label)):
        assert mine.get_horizontalalignment() == theirs.get_horizontalalignment()
        assert mine.get_position() == pytest.approx(theirs.get_position())
    with pytest.raises(SimplydataError, match="where"):
        lines_of(curve).label_x("t", where="top")
    with pytest.raises(SimplydataError, match="where"):
        lines_of(curve).write_title_on_top("t", where="centre")


def test_note_across_the_chart(curve):
    """Text watermark: big, faint, slanted text in the middle of the plot area."""
    ax = lines_of(curve).write_note("DRAFT", across_chart=True)._render().axes[0]
    mark = [t for t in ax.texts if t.get_text() == "DRAFT"][0]
    assert mark.get_transform() == ax.transAxes and mark.get_position() == (0.5, 0.5)
    assert mark.get_alpha() == 0.3 and mark.get_rotation() == 30
    assert mark.get_fontsize() == pytest.approx(4 * 12)
    for bad in (dict(x=1, y=2), dict(where="top"), dict(with_box=True)):
        with pytest.raises(SimplydataError, match="across_chart"):
            lines_of(curve).write_note("DRAFT", across_chart=True, **bad)


def test_note_on_a_round_chart_reads_the_angle_in_its_turn(weather):
    """Annotate polar plots: x= is the angle in the chart's own turn. On the old code x=90 was read as 90 radians."""
    chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed")
    chart.write_note("calm", x=90, y=2)
    note = [t for t in chart._render().axes[0].texts if t.get_text() == "calm"][0]
    assert note.xy == pytest.approx((np.pi / 2, 2))
    hours = pd.DataFrame({"hour": [0, 6, 12, 18], "load": [1, 2, 3, 4]})
    chart = sdata.chart(hours).draw_polar(angle="hour", distance="load", full_turn=24).write_note("six", x=6, y=2)
    note = [t for t in chart._render().axes[0].texts if t.get_text() == "six"][0]
    assert note.xy == pytest.approx((np.pi / 2, 2))


def test_add_to_legend(curve, weather):
    """Compose custom legends: a Line2D or Patch handed to Axes.legend(handles=)."""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    ax = lines_of(curve).add_to_legend("Flood level", colour="red")._render().axes[0]
    legend = ax.get_legend()
    assert [t.get_text() for t in legend.get_texts()] == ["Flood level"]
    handle = legend.legend_handles[0]
    assert isinstance(handle, Line2D) and matplotlib.colors.to_hex(handle.get_color()) == "#ff0000"
    chart = sdata.chart(weather).draw_lines(x="month_number", y="temperature", colour="city")
    chart.add_to_legend("Observed", colour="black", drawn_as="dot").add_to_legend("Range", drawn_as="box")
    legend = chart._render().axes[0].get_legend()
    texts = [t.get_text() for t in legend.get_texts()]
    assert texts[-2:] == ["Observed", "Range"] and len(texts) == weather["city"].nunique() + 2
    assert legend.get_title().get_text() == "city"
    dot, box = legend.legend_handles[-2:]
    assert dot.get_marker() == "o" and dot.get_linestyle() == "None" and isinstance(box, Patch)
    # the legend words move the whole legend, entries included
    chart.put_legend_at_top()
    fig = chart._render()
    assert [t.get_text() for t in fig.legends[0].get_texts()][-2:] == ["Observed", "Range"]
    with pytest.raises(SimplydataError, match="drawn_as"):
        lines_of(curve).add_to_legend("x", drawn_as="lines")


# ====================================================================== O: axis lines and ticks
def test_axes_through_zero(curve):
    """Centered spines with arrows: spines[["left", "bottom"]].set_position("zero") and the ">" and "^" markers."""
    ax = lines_of(curve).put_axes_through_zero(with_arrows=True)._render().axes[0]
    own = Figure().add_subplot()
    own.spines[["left", "bottom"]].set_position("zero")
    for side in ("left", "bottom"):
        assert ax.spines[side].get_position() == own.spines[side].get_position()
        assert ax.spines[side].get_visible()
    assert not ax.spines["top"].get_visible() and not ax.spines["right"].get_visible()
    markers = sorted(line.get_marker() for line in ax.lines if line.get_marker() in (">", "^"))
    assert markers == [">", "^"]
    assert len([line for line in lines_of(curve).put_axes_through_zero(with_arrow=True)._render().axes[0].lines
                if line.get_marker() in (">", "^")]) == 2  # the singular spelling works too
    with pytest.raises(SimplydataError, match="0 is not on the x-axis"):
        lines_of(curve.assign(x=curve["x"] + 10)).put_axes_through_zero()._render()


def test_hide_some_sides_of_the_frame(curve):
    """Spines / Dropped spines: spines[...].set_visible(False) and set_position(("outward", 10))."""
    ax = lines_of(curve).use_style("ggplot").hide_frame("top", "right", move_out=10)._render().axes[0]
    assert not ax.spines["top"].get_visible() and not ax.spines["right"].get_visible()
    assert ax.spines["left"].get_position() == ("outward", 10.0) == ax.spines["bottom"].get_position()
    assert ax.axison  # the frame is not hidden as a whole
    assert not lines_of(curve).hide_frame()._render().axes[0].axison  # no sides: everything goes, as before
    with pytest.raises(SimplydataError, match="needs the sides"):
        lines_of(curve).hide_frame(move_out=10)
    with pytest.raises(SimplydataError, match="side"):
        lines_of(curve).hide_frame("up")


def test_frame_colour(curve):
    """Customizing figure and axes appearance: the frame lines, ticks, their numbers and axis names in one colour."""
    ax = lines_of(curve).use_background_colour("black").use_frame_color("white").label_x("x")._render().axes[0]
    white = matplotlib.colors.to_rgba("white")
    assert all(np.allclose(s.get_edgecolor(), white) for s in ax.spines.values())
    assert all(np.allclose(matplotlib.colors.to_rgba(t.get_color()), white) for t in ax.get_xticklabels())
    assert np.allclose(matplotlib.colors.to_rgba(ax.xaxis.label.get_color()), white)
    assert ax.xaxis.get_major_ticks()[0].tick1line.get_color() == "white"
    with pytest.raises(SimplydataError, match="colour"):
        lines_of(curve).use_frame_colour("no such colour")


def test_symmetric_log_and_other_scales_already_work(curve):
    """Symlog scale / Scales overview: these already worked before batches 3-4 (test only)."""
    assert lines_of(curve).use_log_scale_y(through_zero=True)._render().axes[0].get_yscale() == "symlog"
    assert lines_of(curve).use_scale_y("asinh")._render().axes[0].get_yscale() == "asinh"
    share = pd.DataFrame({"x": [1, 2, 3], "y": [0.1, 0.5, 0.9]})
    assert lines_of(share).use_scale_y("logit")._render().axes[0].get_yscale() == "logit"
    assert lines_of(share).use_scale_y("square root")._render().axes[0].get_yscale() == "function"


def test_names_between_the_ticks(days):
    """Centered ticklabels: the month names sit in the middle of their month, on small ticks with no marks."""
    ax = sdata.chart(days).draw_lines(x="date", y="v").put_ticks_x(every="month", labels_between=True)._render().axes[0]
    major = [p for p in ax.xaxis.get_majorticklocs() if ax.get_xlim()[0] <= p <= ax.get_xlim()[1]]
    minor = list(ax.xaxis.get_minorticklocs())
    assert isinstance(ax.xaxis.get_major_formatter(), ticker.NullFormatter)
    assert minor[0] == pytest.approx((major[0] + major[1]) / 2)
    names = [t.get_text() for t in ax.xaxis.get_minorticklabels()]
    assert names[1] == "Feb" and all(names)
    assert ax.xaxis.get_minor_ticks()[0].tick1line.get_markersize() == 0
    with pytest.raises(SimplydataError, match="labels_between"):
        sdata.chart(days).put_ticks_x(labels_between="yes")


def test_leave_out_missing_dates():
    """Custom tick formatter for time series: business days drawn one step apart (no empty weekends)."""
    data = pd.DataFrame({"date": pd.bdate_range("2026-01-05", periods=20), "price": np.arange(20.0)})
    ax = sdata.chart(data).draw_lines(x="date", y="price").use_scale_x("leave out missing dates")._render().axes[0]
    assert ax.get_xscale() == "function"
    places = mdates.date2num(data["date"])
    forward = ax.xaxis.get_transform().transform(places)
    assert np.allclose(np.diff(forward), np.diff(forward)[0])  # Friday to Monday is one step, as Monday to Tuesday
    ticks = ax.xaxis.get_majorticklocs()
    assert set(np.round(ticks, 6)) <= set(np.round(places, 6))  # every tick is on a date of a row
    # the ticks are written as dates, as on any date axis (ConciseDateFormatter), not as day numbers ("20458")
    laid_out(ax.figure)
    words = [t.get_text() for t in ax.get_xticklabels() if t.get_text()]
    assert words == mdates.ConciseDateFormatter(ax.xaxis.get_major_locator()).format_ticks(ticks)
    assert words and not any(w.isdigit() and len(w) > 4 for w in words), words
    with pytest.raises(SimplydataError, match="needs dates"):
        sdata.chart(data.assign(date=range(20))).draw_lines(x="date", y="price") \
            .use_scale_x("leave out missing dates")._render()


def test_leave_out_missing_dates_writes_dates_on_the_ticks():
    """Regression (review of batches 3-4): set_xscale("function") gave the axis plain number labels, so the ticks
    read "20458", "20465" ... (day numbers). The dates come back after the scale is set: matplotlib's short dates,
    or a date look given before (write_ticks_x_as("31 Jan"))."""
    data = pd.DataFrame({"date": pd.bdate_range("2026-01-01", periods=30), "price": np.arange(30.0)})
    ax = laid_out(sdata.chart(data).draw_lines(x="date", y="price").use_scale_x("leave out missing dates")
                  ._render()).axes[0]
    assert isinstance(ax.xaxis.get_major_formatter(), mdates.ConciseDateFormatter)
    words = [t.get_text() for t in ax.get_xticklabels() if t.get_text()]
    dates = mdates.num2date(ax.xaxis.get_majorticklocs())
    assert len(words) == len(dates) >= 3
    for word, date in zip(words, dates):  # each tick names its own day (or its month, with the year)
        named = (word.isdigit() and int(word) == date.day) or date.strftime("%b") in word or str(date.year) in word
        assert named, (word, date)
    ax = laid_out(sdata.chart(data).draw_lines(x="date", y="price").write_ticks_x_as("31 Jan")
                  .use_scale_x("leave out missing dates")._render()).axes[0]
    want = [d.strftime("%d %b") for d in mdates.num2date(ax.xaxis.get_majorticklocs())]
    assert [t.get_text() for t in ax.get_xticklabels() if t.get_text()] == want


def test_sign_or_unit_with_every_tick_number(curve):
    """Dollar ticks: StrMethodFormatter("${x:,.2f}")."""
    data = curve.assign(y=curve["y"] * 1000)
    ax = lines_of(data).write_ticks_y_as("thousands", with_decimals=2, starting_with="$") \
        .write_ticks_x_as(ending_with=" km")._render().axes[0]
    own = ticker.StrMethodFormatter("${x:,.2f}")
    ticks = ax.get_yticks()
    assert ax.yaxis.get_major_formatter().format_ticks(ticks) == own.format_ticks(ticks)
    assert all(t.endswith(" km") for t in ax.xaxis.get_major_formatter().format_ticks(ax.get_xticks()))
    with pytest.raises(SimplydataError, match="starting_with"):
        lines_of(data).write_ticks_y_as(starting_with=5)


def test_text_with_one_dollar_sign_is_read_back_as_drawn(curve):
    """Found by this batch's reliability case: get_text_drawn() took any $ for maths and dropped it, so "$40.00"
    came back as "40.00". matplotlib shows text as maths only with an even number of $ (cbook.is_math_text). On the
    old code plain_text("$40.00") gave "40.00" (the first assert)."""
    from simplydata._read_back import plain_text

    assert plain_text("$40.00") == "$40.00" and plain_text(r"costs \$5") == "costs $5"
    assert plain_text(r"$\mathdefault{10^{2}}$") == "10²"  # maths is still read as it is shown
    chart = lines_of(curve).write_ticks_y_as(with_decimals=2, starting_with="$")
    words = chart.get_text_drawn().keep_rows_where("part", is_equal_to="tick y").get_column("text")
    assert words and all(w.startswith("$") for w in words)


def test_short_dates(days):
    """ConciseDateFormatter: write_ticks_x_as("short dates")."""
    ax = sdata.chart(days).draw_lines(x="date", y="v").write_ticks_x_as("short dates")._render().axes[0]
    assert isinstance(ax.xaxis.get_major_formatter(), mdates.ConciseDateFormatter)
    with pytest.raises(SimplydataError, match="dates"):
        sdata.chart(pd.DataFrame({"x": [1, 2], "y": [1, 2]})).draw_lines(x="x", y="y") \
            .write_ticks_x_as("short dates")._render()


def test_short_numbers_with_a_unit(curve):
    """Engineering notation: EngFormatter(unit="Hz", places=1); "engineering" means the same."""
    data = curve.assign(y=curve["y"] * 1000)
    for name in ("short numbers", "engineering"):
        ax = lines_of(data).write_ticks_y_as(name, with_decimals=1, ending_with="Hz")._render().axes[0]
        ticks = ax.get_yticks()
        own = ticker.EngFormatter(unit="Hz", places=1)
        own.set_axis(ax.yaxis)
        assert ax.yaxis.get_major_formatter().format_ticks(ticks) == own.format_ticks(ticks)
    assert "kHz" in "".join(ax.yaxis.get_major_formatter().format_ticks(ticks))


def test_multiples_of_pi():
    """Radian ticks: ticks at every half pi, written as fractions of pi."""
    chart = sdata.chart().draw_curve("sin(x)", between=[0, 6.3]).write_ticks_x_as("multiples of pi")
    ax = chart._render().axes[0]
    ticks = [t for t in ax.get_xticks() if 0 <= t <= 6.3]
    assert np.allclose(ticks, np.arange(len(ticks)) * np.pi / 2)
    assert ax.xaxis.get_major_formatter().format_ticks(ticks) == ["0", "π/2", "π", "3π/2", "2π"][:len(ticks)]
    with pytest.raises(SimplydataError, match="with_decimals"):
        sdata.chart().write_ticks_x_as("pi", with_decimals=1)


def test_ticks_on_the_top_and_right(curve):
    """Move x/y-axis ticks and labels on top and right / Simple Axisline4."""
    ax = lines_of(curve).put_ticks_x(where="top").put_ticks_y(where="both")._render().axes[0]
    tick = ax.xaxis.get_major_ticks()[0]
    assert tick.tick2line.get_visible() and tick.label2.get_visible() and not tick.label1.get_visible()
    ytick = ax.yaxis.get_major_ticks()[0]
    assert ytick.label1.get_visible() and ytick.label2.get_visible()
    assert ax.spines["top"].get_visible()
    # after add_second_x, where="top" sets the ticks of the top scale, in its units
    chart = lines_of(curve).add_second_x(formula="x * 2", labelled="double")
    chart.put_ticks_x(0, 3, labels=["zero", "three"], where="top")
    fig = chart._render()
    top = fig.axes[0].child_axes[0]
    assert list(top.get_xticks()) == [0, 3] and [t.get_text() for t in top.get_xticklabels()] == ["zero", "three"]
    with pytest.raises(SimplydataError, match="where"):
        lines_of(curve).put_ticks_y(where="top")


def test_group_names_under_the_axis():
    """Multilevel (nested) ticks: a second row of names for the larger groups, with long lines between them."""
    data = pd.DataFrame({"month": ["Jan25", "Feb25", "Mar25", "Jan26", "Feb26", "Mar26"],
                         "year": [2025, 2025, 2025, 2026, 2026, 2026], "rain": [1, 2, 3, 4, 5, 6]})
    ax = sdata.chart(data).draw_bars(x="month", y="rain").put_ticks_x(grouped_by="year")._render().axes[0]
    names, lines = ax.child_axes
    assert list(names.get_xticks()) == pytest.approx([1.0, 4.0])
    assert [t.get_text() for t in names.get_xticklabels()] == ["2025", "2026"]
    assert list(lines.get_xticks()) == pytest.approx([2.5])
    # the places come from the axis: with the bars in another order, the names follow them
    chart = sdata.chart(data).draw_bars(x="month", y="rain").order_x("Jan26", "Feb26", "Mar26")
    names = chart.put_ticks_x(grouped_by="year")._render().axes[0].child_axes[0]
    assert [t.get_text() for t in names.get_xticklabels()] == ["2026", "2025"]
    shared = data.assign(month=["Jan", "Feb", "Mar"] * 2)
    with pytest.raises(SimplydataError, match="falls in 2 groups"):
        sdata.chart(shared).draw_bars(x="month", y="rain").put_ticks_x(grouped_by="year")._render()
    mixed = sdata.chart(data).draw_bars(x="month", y="rain").order_x("Jan25", "Jan26")
    with pytest.raises(SimplydataError, match="not next to each other"):
        mixed.put_ticks_x(grouped_by="year")._render()


# ====================================================================== T: output
def test_several_charts_in_one_pdf(curve, tmp_path):
    """Multipage PDF: one chart on each page (backend_pdf.PdfPages)."""
    a, b = lines_of(curve), sdata.chart(curve).draw_dots(x="x", y="y")
    path = tmp_path / "report.pdf"
    a.save(path, with_more_pages=[b, sdata.put_side_by_side(a, b)])
    data = path.read_bytes()
    assert data.count(b"/Type /Page\n") + data.count(b"/Type /Page ") + data.count(b"/Type /Page>") == 3
    with pytest.raises(SimplydataError, match=r"\.pdf"):
        a.save(tmp_path / "x.png", with_more_pages=[b])
    with pytest.raises(SimplydataError, match="charts"):
        a.save(tmp_path / "x.pdf", with_more_pages=["b"])


def test_more_pages_keep_a_size_in_pixels_and_refuse_an_animation(curve, tmp_path):
    """Regression (review of batches 3-4): save(with_more_pages=) left out what save() does for
    set_size(unit="pixels") (the page is that many pixels at the resolution) and its check that a picture is not too
    big, and it took an animation as the first page."""
    import re

    sized = lines_of(curve).set_size(600, 300, unit="pixels")
    path = tmp_path / "pixels.pdf"
    sized.save(path, resolution=150, with_more_pages=[lines_of(curve).set_size(900, 450, unit="pixels")])
    boxes = [tuple(float(v) for v in m.groups()) for m in
             re.finditer(rb"/MediaBox \[\s*0 0 ([\d.]+) ([\d.]+)\s*\]", path.read_bytes())]
    # in points (72 to an inch): 600 x 300 pixels at 150 dpi is 4 x 2 inches, 900 x 450 is 6 x 3
    assert sorted(boxes) == [pytest.approx((288.0, 144.0)), pytest.approx((432.0, 216.0))]
    big = lines_of(curve).set_size(70000, 300, unit="pixels")  # 70,000 pixels wide at any resolution
    with pytest.raises(SimplydataError, match="too big"):
        lines_of(curve).save(tmp_path / "big.pdf", resolution=300, with_more_pages=[big])
    assert not (tmp_path / "big.pdf").exists()  # stopped before anything is written
    steps = curve.assign(step=np.arange(len(curve)) % 3)
    animation = sdata.chart(steps).draw_dots(x="x", y="y").animate(over="step")
    with pytest.raises(SimplydataError, match="Page 1 is an animation"):
        animation.save(tmp_path / "anim.pdf", with_more_pages=[lines_of(curve)])


# ====================================================================== N: page layout
def test_third_y_axis(weather):
    """Multiple y-axis with Spines: a third twinx with its right spine at ("axes", 1.2)."""
    chart = sdata.chart(weather).draw_lines(x="month_number", y="temperature")
    chart.add_third_y("wind_speed", labelled="Wind (m/s)")  # written first: drawn after the second y all the same
    chart.add_second_y("rain")
    ax = chart._render().axes[0]
    twins = [a for a in ax.figure.axes if a is not ax]
    assert len(twins) == 2
    third = [a for a in twins if a.get_ylabel() == "Wind (m/s)"][0]
    assert third.spines["right"].get_position() == ("axes", 1.2)
    means = weather.groupby("month_number")["wind_speed"].mean()
    assert np.allclose(third.lines[0].get_ydata(), means.to_numpy())
    colours = {matplotlib.colors.to_hex(a.lines[0].get_color()) for a in [ax] + twins}
    assert len(colours) == 3  # each axis its own colour
    legend = next(a.get_legend() for a in [ax] + twins if a.get_legend() is not None)
    assert [t.get_text() for t in legend.get_texts()] == ["temperature", "rain", "Wind (m/s)"]
    with pytest.raises(SimplydataError, match="add_second_y"):
        sdata.chart(weather).draw_lines(x="month_number", y="temperature").add_third_y("rain")._render()


@pytest.mark.parametrize("drawn_as", ["lines", "dots", "bars"])
@pytest.mark.parametrize("place", ["put_legend_at_bottom", "put_legend_at_top", "put_legend_inside", None])
def test_each_line_of_a_second_and_third_y_axis_is_in_the_legend_once(weather, place, drawn_as):
    """A labelled line stood twice in a moved legend, as "Wind" and as "wind_speed" (final check 2026-12-30)."""
    chart = sdata.chart(weather).draw_lines(x="month_number", y="temperature")
    chart.add_second_y("rain", labelled="Rain (mm)", drawn_as=drawn_as)
    chart.add_third_y("wind_speed", labelled="Wind (km/h)")
    if place:
        getattr(chart, place)()
    fig = chart._render()
    legends = [a.get_legend() for a in fig.axes if a.get_legend() is not None] + list(fig.legends)
    assert [[t.get_text() for t in legend.get_texts()] for legend in legends] == [
        ["temperature", "Rain (mm)", "Wind (km/h)"]]
    assert {"rain", "wind_speed"} <= set(chart.get_numbers_drawn().as_pandas()["series"])  # still by their columns


def test_charts_with_no_gaps(curve):
    """Adjacent subplots: the charts touch; only the bottom chart keeps its x numbers."""
    a, b, c = (lines_of(curve.assign(y=curve["y"] * k)) for k in (1, 2, 3))
    fig = laid_out(sdata.put_one_above_other(a, b, c, same_x=True, with_no_gaps=True)._render())
    axes = sorted(fig.axes, key=lambda ax: -ax.get_window_extent().y0)
    for upper, lower in zip(axes, axes[1:]):  # in pixels: the bottom of one is the top of the next
        assert upper.get_window_extent().y0 == pytest.approx(lower.get_window_extent().y1, abs=1.5)
        assert not any(t.get_visible() and t.get_text() for t in upper.get_xticklabels())
    assert any(t.get_text() for t in axes[-1].get_xticklabels())
    with pytest.raises(SimplydataError, match="same_x=True"):
        sdata.put_one_above_other(a, b, with_no_gaps=True)
    with pytest.raises(SimplydataError, match="same_y=True"):
        sdata.put_side_by_side(a, b, with_no_gaps=True)


def test_no_gaps_on_a_page_inside_a_page(curve):
    """Regression (review of batches 3-4): with_no_gaps=True on a page placed inside another page kept a gap of
    about 17 pixels, because the room was set to 0 only for a page drawn on its own. Now its charts touch inside the
    bigger page too, and the bigger page keeps room between its own parts."""
    a, b, c = (lines_of(curve.assign(y=curve["y"] * k)) for k in (1, 2, 3))
    inner = sdata.put_one_above_other(a, b, same_x=True, with_no_gaps=True)
    fig = laid_out(sdata.put_side_by_side(inner, c)._render())
    part = fig.subfigs[0]
    upper, lower = sorted([ax for ax in fig.axes if ax.get_figure(root=False) in part.subfigs],
                          key=lambda ax: -ax.get_window_extent().y0)
    assert upper.get_window_extent().y0 == pytest.approx(lower.get_window_extent().y1, abs=1.5)
    other = [ax for ax in fig.axes if ax not in (upper, lower)][0]
    assert other.get_tightbbox().x0 - max(upper.get_tightbbox().x1, lower.get_tightbbox().x1) > 3
    side = sdata.put_side_by_side(a, b, same_y=True, with_no_gaps=True)
    fig = laid_out(sdata.put_one_above_other(side, c)._render())
    left, right = sorted([ax for ax in fig.axes if ax.get_figure(root=False) in fig.subfigs[0].subfigs],
                         key=lambda ax: ax.get_window_extent().x0)
    assert left.get_window_extent().x1 == pytest.approx(right.get_window_extent().x0, abs=1.5)


def test_close_up_lines(curve):
    """Axes zoom effect: the stretch of the first chart is shaded and joined to the close-up by two lines."""
    from mpl_toolkits.axes_grid1.inset_locator import BboxConnector, BboxPatch

    whole, close = lines_of(curve), lines_of(curve).set_range_x(-1, 1)
    fig = laid_out(sdata.put_one_above_other(whole, close, with_close_up_lines=True)._render())
    top, bottom = sorted(fig.axes, key=lambda ax: -ax.get_window_extent().y0)
    shades = [p for p in top.patches if isinstance(p, BboxPatch)]
    joins = [p for p in bottom.patches if isinstance(p, BboxConnector)]
    assert len(shades) == 1 and len(joins) == 2
    # the shaded stretch is the close-up's x range on the first chart
    corners = top.transData.inverted().transform(shades[0].bbox.get_points())
    assert corners[:, 0] == pytest.approx([-1, 1], abs=1e-6)
    wide = lines_of(curve.assign(x=curve["x"] * 3))
    with pytest.raises(SimplydataError, match="not inside chart 1"):
        sdata.put_side_by_side(whole, wide, with_close_up_lines=True)._render()
    with pytest.raises(SimplydataError, match="at least two"):
        sdata.put_side_by_side(whole, with_close_up_lines=True)


def test_one_axis_name_for_a_page(curve):
    """Figure labels: supxlabel and supylabel. On the old code page.label_x stopped ('has no word label_x')."""
    page = sdata.put_side_by_side(lines_of(curve), lines_of(curve)).label_x("Day").label_y("Rain (mm)", where="top")
    fig = page._render()
    assert fig.get_supxlabel() == "Day" and fig.get_supylabel() == "Rain (mm)"
    assert all(ax.get_xlabel() == "" and ax.get_ylabel() == "" for ax in fig.axes)
    assert fig._supylabel.get_verticalalignment() == "top"


def test_page_inside_a_page(curve):
    """Figure subfigures / Nested Gridspecs: a page is one part of a bigger page, with its own title. On the old code
    a page given to put_side_by_side was refused ('already a page of charts')."""
    a, b, c = (lines_of(curve.assign(y=curve["y"] * k)) for k in (1, 2, 3))
    left = sdata.put_one_above_other(a, b).write_title_on_top("Sites")
    page = sdata.put_side_by_side(left, c, with_letters=True).write_title_on_top("All")
    fig = page._render()
    assert len(fig.axes) == 3
    outer = fig.subfigs
    assert len(outer) == 2 and len(outer[0].subfigs) == 2
    assert outer[0]._suptitle.get_text() == "Sites" and fig._suptitle.get_text() == "All"
    assert "A page of 2 charts, one above the other." in page._description()
    pdf = io.BytesIO()
    fig.savefig(pdf, format="pdf")
