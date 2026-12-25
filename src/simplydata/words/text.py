"""Words and labels on a chart."""

from __future__ import annotations

from .._typing import _Same

from .._typing import _Same

import numbers

import matplotlib as mpl
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.text import Annotation

from .._core import PHASES, chart_note
from .._data import is_listlike
from .._errors import SimplydataError, column_error, friendly, suggest
from .axes import tick_position

FONT_KINDS = ("serif", "sans-serif", "monospace", "cursive", "fantasy")


def installed_font(name):
    """The installed font's own name for `name` (any capitals), or a friendly error with close names."""
    from matplotlib import font_manager

    if name.lower() in FONT_KINDS:
        return name.lower()
    fonts = sorted({f.name for f in font_manager.fontManager.ttflist})
    by_lower = {f.lower(): f for f in fonts}
    if name.lower() in by_lower:
        return by_lower[name.lower()]
    lower = name.lower()
    close = [f for f in fonts if lower in f.lower() or f.lower() in lower]
    close += [by_lower[g] for g in suggest(lower, list(by_lower), n=5, cutoff=0.5) if by_lower[g] not in close]
    lines = [f'.use_font() cannot find the font "{name}" on this computer.']
    if close:
        lines.append("Installed fonts with a similar name: " + ", ".join(f'"{f}"' for f in close[:8]))
    else:
        lines.append("Some installed fonts: " + ", ".join(f'"{f}"' for f in fonts[:8]))
    lines.append('Or use a kind of font: "serif", "sans-serif" or "monospace". '
                 "After installing a new font, restart Python.")
    raise SimplydataError("\n".join(lines))


FONT_FILE_ENDS = (".ttf", ".otf", ".ttc")


def need_latex():
    """use_font("LaTeX") needs the latex program, and dvipng or Ghostscript for pictures (as matplotlib's
    text.usetex does): a plain message if they are not on the computer."""
    import shutil

    if shutil.which("latex") is None or (shutil.which("dvipng") is None and shutil.which("gs") is None
                                         and shutil.which("gswin64c") is None and shutil.which("gswin32c") is None):
        raise SimplydataError('.use_font("LaTeX") sets the text with LaTeX, but LaTeX is not installed on this '
                              "computer (it needs the latex program, and dvipng or Ghostscript).\nInstall a LaTeX "
                              "system such as TeX Live or MiKTeX, or use a font that looks like it: "
                              'chart.use_font("serif").')


ARROW_OFFSET = 40  # points between a note and the place its arrow points at


# ---------------------------------------------------------------- long text wraps (matplotlib gallery batch 3)
def _text_width(text, prop) -> float:
    """The width of one line of text in points (matplotlib's text-to-path measure, as Text(wrap=True) measures)."""
    from matplotlib.textpath import text_to_path

    return text_to_path.get_text_width_height_descent(text, prop, ismath=False)[0]


def wrapped(text, room, size, weight="normal"):
    """The text with line breaks so that no line is wider than `room` points (a word longer than that keeps its own
    line). Text that already fits, maths in $...$ and text set by LaTeX are kept as they are."""
    from matplotlib.font_manager import FontProperties

    text = str(text)
    if "$" in text or mpl.rcParams["text.usetex"] or room <= 0:
        return text
    prop = FontProperties(size=size, weight=weight)
    out = []
    for line in text.split("\n"):
        if _text_width(line, prop) <= room:
            out.append(line)
            continue
        current = ""
        for word in line.split(" "):
            trial = word if not current else current + " " + word
            if current and _text_width(trial, prop) > room:
                out.append(current)
                current = word
            else:
                current = trial
        out.append(current)
    return "\n".join(out)


def _room(fig_or_ax, share=0.95) -> float:
    """The width in points of a figure, a chart on a page (a sub-figure) or a plot area, times `share`."""
    dpi = (fig_or_ax.get_figure(root=True) if hasattr(fig_or_ax, "get_figure") else fig_or_ax).dpi
    return fig_or_ax.bbox.width * 72.0 / dpi * share


def _title_size():
    return mpl.rcParams["axes.titlesize"], mpl.rcParams["axes.titleweight"]


# where= of write_title_on_top and of label_x / label_y: the plain place and matplotlib's loc=
TITLE_PLACES = {"left": "left", "middle": "center", "right": "right"}
LABEL_X_PLACES = {"left": "left", "middle": "center", "right": "right"}
LABEL_Y_PLACES = {"bottom": "bottom", "middle": "center", "top": "top"}
# a text over the whole figure (suptitle, supxlabel, supylabel) at its left, middle or right
_FIGURE_PLACES = {"left": (0.02, "left"), "bottom": (0.02, "left"), "middle": (0.5, "center"),
                  "right": (0.98, "right"), "top": (0.98, "right")}


def _look(gap=None, colour=None, size=None, panel=True):
    """gap=, colour= and size= of a title or an axis name (missing-pieces names, item 15): matplotlib's pad= (titles)
    or labelpad= (axis names), color= and fontsize=. A name shared by small charts has no gap of its own."""
    found = {}
    if colour is not None:
        found["color"] = colour
    if size is not None:
        found["fontsize"] = size
    if gap is not None and panel:
        found["gap"] = gap
    return found


def _check_look(step, gap, colour, size, bold=None, italic=None, edge_colour=None):
    """The checked gap=, colour= and size= of write_title_on_top, label_x and label_y (and bold=, italic=,
    edge_colour=: matplotlib gaps, batch 3)."""
    from .look import check_colour
    from .mpl_gaps import check_text_style

    style = check_text_style(step, bold, italic, edge_colour)

    if gap is not None and (isinstance(gap, bool) or not isinstance(gap, numbers.Real) or not np.isfinite(gap)
                            or gap < 0):
        raise SimplydataError(f".{step}() needs gap= to be a number of points, 0 or more (such as gap=20), not "
                              f"{gap!r}.")
    if size is not None and (isinstance(size, bool) or not isinstance(size, numbers.Real) or not np.isfinite(size)
                             or size <= 0):
        raise SimplydataError(f".{step}() needs size= to be a font size in points above 0 (such as size=14), not "
                              f"{size!r}.")
    if colour is not None:
        check_colour(colour, step)
    return {**{k: (float(v) if k != "colour" else v) for k, v in (("gap", gap), ("colour", colour), ("size", size))
               if v is not None}, **style}


def _shared_gap_note(gap):
    if gap is not None:
        line = ("Note: gap= sets the space of the name of one chart; with small charts the shared name keeps its "
                "place.")
        chart_note(line, lambda _count, line=line: line)


def _title_top(ctx, text, where="middle", gap=None, colour=None, size=None, **style):
    from .mpl_gaps import style_text

    title_size, weight = _title_size()
    text = wrapped(text, _room(ctx.fig), title_size if size is None else size, weight)
    if len(ctx.axes) == 1:
        look = _look(gap, colour, size)
        if "gap" in look:
            look["pad"] = look.pop("gap")
        written = ctx.ax.set_title(text, loc=TITLE_PLACES[where], **look)
    else:
        _shared_gap_note(gap)
        x, ha = _FIGURE_PLACES[where]
        written = ctx.fig.suptitle(text, fontweight="bold", x=x, ha=ha,
                                   **_look(colour=colour, size=size, panel=False))
    style_text(written, **style)  # bold=, italic=, edge_colour= (matplotlib gaps, batch 3)


def _label_x(ctx, text, where="middle", gap=None, colour=None, size=None, **style):
    from .mpl_gaps import style_text

    if len(ctx.axes) == 1:
        look = _look(gap, colour, size)
        if "gap" in look:
            look["labelpad"] = look.pop("gap")
        written = ctx.ax.set_xlabel(text, loc=LABEL_X_PLACES[where], **look)
    else:
        _shared_gap_note(gap)
        for ax in ctx.axes:
            ax.set_xlabel("")
        x, ha = _FIGURE_PLACES[where]
        written = ctx.fig.supxlabel(text, fontweight="bold", x=x, ha=ha,
                                    **_look(colour=colour, size=size, panel=False))
    style_text(written, **style)  # bold=, italic=, edge_colour= (matplotlib gaps, batch 3)


def _label_y(ctx, text, where="middle", gap=None, colour=None, size=None, **style):
    from .mpl_gaps import style_text

    if len(ctx.axes) == 1:
        look = _look(gap, colour, size)
        if "gap" in look:
            look["labelpad"] = look.pop("gap")
        written = ctx.ax.set_ylabel(text, loc=LABEL_Y_PLACES[where], **look)
    else:
        _shared_gap_note(gap)
        for ax in ctx.axes:
            ax.set_ylabel("")
        y, _ = _FIGURE_PLACES[where]
        written = ctx.fig.supylabel(text, fontweight="bold", y=y, va={"bottom": "bottom", "middle": "center",
                                                                      "top": "top"}[where],
                                    **_look(colour=colour, size=size, panel=False))
    style_text(written, **style)  # bold=, italic=, edge_colour= (matplotlib gaps, batch 3)


# ---------------------------------------------------------------- caption
def _small_title_under_title(ctx, text, gap=None):
    """write_small_title_under_title (reflex names #11, approved by Manish 2026-12-02): a smaller line under the
    title, as ggplot2 labs(subtitle=). One chart: the line hangs just above the plot area (an Annotation of the axes,
    so constrained layout makes room) and the title moves up by the line's height (its pad, as
    Axes.set_title(pad=)). Several panels: the line sits under Figure.suptitle."""
    style = dict(fontsize=0.85 * mpl.rcParams["font.size"], fontweight="normal")
    text = wrapped(text, _room(ctx.fig), style["fontsize"])
    lines = text.count(chr(10)) + 1
    if len(ctx.axes) == 1:
        ax = ctx.ax
        line = ax.annotate(text, xy=(0.5, 1), xycoords="axes fraction", xytext=(0, 4), textcoords="offset points",
                           ha="center", va="bottom", annotation_clip=False, **style)
        line.simplydata_part = "small title"
        base = mpl.rcParams["axes.titlepad"] if gap is None else gap
        ax._set_title_offset_trans(float(base) + 4 + 1.25 * style["fontsize"] * lines)
        return
    title = ctx.fig.get_suptitle()
    if not title:
        ctx.fig.suptitle(text, **style).simplydata_part = "small title"
        return
    found = ctx.fig._suptitle
    found.set_text(title + chr(10) * lines)  # an empty line under the title, where the small title sits
    line = Annotation(text, xy=(0.5, 0), xycoords=found, ha="center", va="bottom", annotation_clip=False, **style)
    line.simplydata_part = "small title"
    ctx.fig.add_artist(line)


def _hide_title(ctx):
    """hide_title: no title above the chart (Axes.set_title("") at each place, and Figure.suptitle emptied)."""
    for ax in ctx.axes:
        for loc in ("left", "center", "right"):
            ax.set_title("", loc=loc)
    if ctx.fig._suptitle is not None:
        ctx.fig._suptitle.set_text("")


def _caption_bottom(ctx, text):
    style = dict(fontsize=0.8 * mpl.rcParams["font.size"], fontweight="normal", alpha=0.8)
    text = wrapped(text, _room(ctx.fig), style["fontsize"])
    if len(ctx.axes) == 1:
        # Hang the caption under the x-axis label. It belongs to the axes, so constrained
        # layout makes room for it, and it moves down when labels are turned or get bigger.
        caption = ctx.ax.annotate(text, xy=(0.5, 0), xycoords=ctx.ax.xaxis.label, xytext=(0, -4),
                                  textcoords="offset points", ha="center", va="top",
                                  annotation_clip=False, **style)
        caption.simplydata_part = "caption"
        return
    # Several panels: the figure's bottom line (supxlabel) is the only text that constrained
    # layout keeps below every panel.
    shared = ctx.fig.get_supxlabel()
    if not shared:
        ctx.fig.supxlabel(text, **style).simplydata_part = "caption"
        return
    # Both a shared x label and a caption: the label gets an empty second line and the
    # caption sits in it, so layout has made room for both.
    label = ctx.fig.supxlabel(shared + "\n", fontweight="bold")
    caption = Annotation(text, xy=(0.5, 0), xycoords=label, ha="center", va="bottom", annotation_clip=False,
                         **style)
    caption.simplydata_part = "caption"
    ctx.fig.add_artist(caption)


# ---------------------------------------------------------------- note
# Fixed places for write_note(where=): (x, y) as parts of the plot area, and how the text is aligned there
# across_chart=True of write_note (matplotlib gallery "Text watermark"): 4 times the font size, 0.3 of full colour,
# turned 30 degrees, in the middle of the plot area
ACROSS_SIZE, ACROSS_ALPHA, ACROSS_ANGLE = 4.0, 0.3, 30
NOTE_PLACES = {"top left": (0.02, 0.98, "left", "top"), "top right": (0.98, 0.98, "right", "top"),
               "bottom left": (0.02, 0.02, "left", "bottom"), "bottom right": (0.98, 0.02, "right", "bottom"),
               "top": (0.5, 0.98, "center", "top"), "bottom": (0.5, 0.02, "center", "bottom"),
               "left": (0.02, 0.5, "left", "center"), "right": (0.98, 0.5, "right", "center"),
               "middle": (0.5, 0.5, "center", "center")}


def _note(ctx, text, x, y, arrow, where=None, box=False, curved=False, across=False, z=None, colour=None,
          style=None):
    """write_note's step; colour= (as on label_x, label_y and write_title_on_top) colours the note's words
    (matplotlib Text.set_color), not its box or arrow."""
    ax = ctx.ax
    before = {id(t) for t in ax.texts}
    _note_drawn(ctx, text, x, y, arrow, where, box, curved, across, z)
    for t in ax.texts:
        if id(t) not in before:
            if colour is not None:
                t.set_color(colour)
            if style:  # bold=, italic=, edge_colour= (matplotlib gaps, batch 3)
                from .mpl_gaps import style_text

                style_text(t, **style)


def say_notes_out_of_sight(fig) -> None:
    """One line for each write_note() at a place outside the axes: matplotlib leaves such a note out without a word.
    A note drawn on several panels is named only when no panel shows it."""
    seen: dict = {}
    for ax in fig.axes:
        if ax.name != "rectilinear":
            continue
        for note in ax.texts:
            if getattr(note, "simplydata_part", None) != "note" or not isinstance(note, mpl.text.Annotation):
                continue
            ax.get_xlim(), ax.get_ylim()  # settles the axes' ranges
            place = (ax.xaxis.convert_units(note.xy[0]), ax.yaxis.convert_units(note.xy[1]))
            key = (note.get_text(), str(note.xy))
            seen[key] = seen.get(key, False) or bool(ax.contains_point(ax.transData.transform(place)))
    for (text, _), shown in seen.items():
        if not shown:
            print(f'Note: "{" ".join(text.split())}" is written at a place outside the axes, so it cannot be seen. Move '
                  "it, or widen the axis with chart.set_range_x(...) or chart.set_range_y(...).")


def _note_drawn(ctx, text, x, y, arrow, where=None, box=False, curved=False, across=False, z=None):
    ax = ctx.ax
    if across:  # across_chart=True: big, faint, slanted text over the middle of the chart (a watermark)
        put = ax.text2D if ax.name == "3d" else ax.text  # a 3D chart's text takes x, y and z
        note = put(0.5, 0.5, text, transform=ax.transAxes, fontsize=ACROSS_SIZE * mpl.rcParams["font.size"],
                       alpha=ACROSS_ALPHA, rotation=ACROSS_ANGLE, ha="center", va="center", zorder=6)
        note.simplydata_part = "note"
        return
    text = wrapped(text, _room(ax, 0.9), mpl.rcParams["font.size"])
    # a soft background in the chart's own colour keeps the words readable over lines and bars
    back = dict(boxstyle="round,pad=0.2", fc=mpl.rcParams["axes.facecolor"], ec="none", alpha=0.85)
    if box:  # with_box=True: a frame round the note
        back = dict(boxstyle="round,pad=0.3", fc=mpl.rcParams["axes.facecolor"], ec=mpl.rcParams["text.color"],
                    lw=0.8)
    if where is not None:  # a fixed place in the plot area, whatever the data (matplotlib's transAxes)
        fx, fy, ha, va = NOTE_PLACES[where]
        put = ax.text2D if ax.name == "3d" else ax.text  # a 3D chart's text takes x, y and z
        note = put(fx, fy, text, transform=ax.transAxes, ha=ha, va=va, bbox=back, zorder=5)
        note.simplydata_part, note.simplydata_where = "note", where
        return
    if ax.name == "3d" or z is not None:  # x, y and z in a 3D box (matplotlib gallery batches 5-6)
        from .gallery_3d_flow import note_3d

        note_3d(ctx, text, x, y, z, back)
        return
    px, py = tick_position(ax, "x", x), tick_position(ax, "y", y)
    if ax.name == "polar" and not isinstance(x, str):  # x is the angle, in the round chart's own turn
        px = float(px) * (ctx.last or {}).get("to_radians", np.pi / 180)
    if not arrow:
        note = ax.annotate(text, xy=(px, py), xytext=(0, 4), textcoords="offset points",
                           ha="center", va="bottom", bbox=back)
        note.simplydata_part = "note"
        return
    # Put the text on the side that points into the chart, so it stays inside.
    data = (ax.xaxis.convert_units(px), ax.yaxis.convert_units(py))
    fx, fy = ax.transAxes.inverted().transform(ax.transData.transform(data))
    dx = -ARROW_OFFSET if fx > 0.6 else ARROW_OFFSET
    dy = -ARROW_OFFSET if fy > 0.6 else ARROW_OFFSET
    arrow_look = dict(arrowstyle="->", color=mpl.rcParams["text.color"], lw=1.2, shrinkA=2, shrinkB=3)
    if curved:  # with_curved_arrow=True: the arrow bends on its way (matplotlib's connectionstyle arc3)
        arrow_look["connectionstyle"] = "arc3,rad=0.3"
    note = ax.annotate(text, xy=(px, py), xytext=(dx, dy), textcoords="offset points",
                       ha="right" if dx < 0 else "left", va="top" if dy < 0 else "bottom", bbox=back,
                       arrowprops=arrow_look)
    note.simplydata_part = "note"


# ---------------------------------------------------------------- numbers on bars
def _text_colour_on(face):
    r, g, b = to_rgb(face)
    return "black" if 0.299 * r + 0.587 * g + 0.114 * b > 0.55 else "white"


# write_numbers_on_bars(style): the formats of write_ticks_x_as that suit a number on a bar (real-chains replay)
BAR_NUMBER_FORMATS = ("thousands", "percent", "short numbers")


def _numbers_on_bars(ctx, decimals, style=None, starting_with="", ending_with=""):
    ax = ctx.ax
    bars = [c for c in ax.containers if isinstance(c, mpl.container.BarContainer)]
    if not bars:
        raise SimplydataError(
            ".write_numbers_on_bars() writes the value on each bar, but this chart has no bars.\n"
            'Add some first, for example chart.draw_bars(x="name", y="marks").'
        )
    sideways = getattr(bars[0], "orientation", "vertical") == "horizontal"

    def where(patch):  # middle of a bar along the category axis
        if sideways:
            return round(patch.get_y() + patch.get_height() / 2, 6)
        return round(patch.get_x() + patch.get_width() / 2, 6)

    # Stacked bars share their places; bars side by side (colour=) do not.
    places = [{where(p) for p in c.patches} for c in bars]
    stacked = len(bars) > 1 and all(p == places[0] for p in places[1:])

    def text(v):
        if v is None or np.isnan(v) or (stacked and v == 0):
            return ""
        if style == "percent":  # as write_ticks_x_as("percent"): matplotlib PercentFormatter
            shown = mpl.ticker.PercentFormatter(xmax=100, decimals=decimals)(v)
        elif style == "short numbers":  # 12.5 k: matplotlib EngFormatter, ending_with= is the unit after k, M ...
            return (starting_with or "") + mpl.ticker.EngFormatter(unit=(ending_with or "").strip(),
                                                                   places=decimals)(v)
        else:
            shown = f"{v:,.{decimals}f}"
        return f"{starting_with or ''}{shown}{ending_with or ''}"

    if stacked:
        for c in bars:
            labels = [text(v) for v in np.ravel(c.datavalues)]
            colour = _text_colour_on(c.patches[0].get_facecolor())
            for t in ax.bar_label(c, labels=labels, label_type="center"):
                t.set_color(colour)
                t.simplydata_part = "number on bar"
        return

    # Error bars: write the number just past the end of the error bar, not across it.
    # (seaborn draws each error bar, caps included, as one line that stays within its bar)
    spans = []
    for line in ax.lines:
        xd, yd = np.asarray(line.get_xdata(), float), np.asarray(line.get_ydata(), float)
        along, value = (yd, xd) if sideways else (xd, yd)
        if len(along) and not np.all(np.isnan(along)):
            spans.append((np.nanmin(along), np.nanmax(along), value))

    def error_ends(patch):
        start = patch.get_y() if sideways else patch.get_x()
        size = patch.get_height() if sideways else patch.get_width()
        lo, hi = sorted((start, start + size))
        found = [val for a, b, val in spans if a >= lo - 1e-9 and b <= hi + 1e-9]
        return np.concatenate(found) if found else None

    for c in bars:
        plain = []
        for patch, v in zip(c.patches, np.ravel(c.datavalues)):
            lab = text(v)
            span = error_ends(patch)
            if span is not None and np.all(np.isnan(span)):  # a bar of one row has no error bar (real-chains
                span = None  # replay, row 737: NumPy warned "All-NaN slice")
            if span is None or not lab:
                plain.append(lab)
                continue
            plain.append("")
            up = v >= 0
            end = np.nanmax(span) if up else np.nanmin(span)
            if sideways:
                number = ax.annotate(lab, xy=(end, where(patch)), xytext=(3 if up else -3, 0),
                                     textcoords="offset points", ha="left" if up else "right", va="center")
            else:
                number = ax.annotate(lab, xy=(where(patch), end), xytext=(0, 3 if up else -3),
                                     textcoords="offset points", ha="center", va="bottom" if up else "top")
            number.simplydata_part = "number on bar"
        for t in ax.bar_label(c, labels=plain, padding=3):
            t.simplydata_part = "number on bar"
    # a little more room at the end of the bars, so the numbers stay inside the chart
    ax.margins(**({"x": 0.12} if sideways else {"y": 0.12}))
    ax.autoscale_view()


# ---------------------------------------------------------------- names on dots
# Each name goes into the first free place around its dot: right, left, above, below, then
# the four corners. A place is free when the name covers no other name and no other dot and
# stays inside the chart. A name with no free place is left out (and a line says how many).
_PLACES = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
NAME_GAP = 2.0  # points between a dot's edge and its name
NAME_ROOM = 2.0  # free points kept around each name, so names never touch


def _text_size(text, size):
    """Width and height of a text in points."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import text_to_path

    width, height, _ = text_to_path.get_text_width_height_descent(
        text, FontProperties(size=size), ismath=False)
    return width, max(height, 0.75 * size) * 1.15


def _overlaps(box, boxes):
    x0, y0, x1, y1 = box
    return any(x0 < b[2] and b[0] < x1 and y0 < b[3] and b[1] < y1 for b in boxes)


def _dots_drawn(ax, marker_lines=False):
    """The dot collections on the chart: (centres in data units, radius in points). marker_lines: also the dots
    drawn as the markers of a line without a line (the tops of draw_sticks); marker_lines="joined": also the dots
    on a line (draw_lines(with_dots=True))."""
    found = []
    for coll in ax.collections:
        offsets = np.asarray(coll.get_offsets(), float)
        if offsets.ndim != 2 or not len(offsets) or coll.get_offset_transform() != ax.transData:
            continue
        sizes = np.asarray(coll.get_sizes(), float)
        radius = float(np.sqrt(sizes.max()) / 2) if len(sizes) else 3.0
        found.append((offsets, radius))
    if marker_lines:
        for line in ax.lines:
            if line.get_marker() in (None, "None", "", " "):
                continue
            if marker_lines != "joined" and line.get_linestyle() not in ("None", "", " "):
                continue
            points = np.column_stack([np.asarray(ax.xaxis.convert_units(line.get_xdata()), dtype=float),
                                      np.asarray(line.get_ydata(), dtype=float)])
            if len(points):
                found.append((points, float(line.get_markersize()) / 2))
    return found


# the chart types whose dots write_names_on_dots names: dots, and the dots on top of draw_sticks (an event timeline,
# matplotlib gallery batch 2)
NAMED_DOT_KINDS = ("dots", "draw_sticks")


def _dots_of_lines(last, names):
    """write_names_on_dots after draw_lines(with_dots=True): the x, y and name of each dot. As the line is drawn, the
    rows of one line with the same x are one dot, at the number show= gives (pandas groupby().agg())."""
    import pandas as pd

    from .._stats import SHOW

    x, y, table = last["x"], last["y"], last["table"]
    rows = pd.DataFrame({"x": table[x].to_numpy(), "y": table[y].to_numpy(), "name": pd.Series(names, dtype=object)})
    if last["lines_by"] is None:  # in_row_order=True, one_line_for_each=: every row is a dot of its own
        return rows
    by = ["x"]
    for column in dict.fromkeys(c for c in last["lines_by"] if c is not None):
        rows[f"line by {column}"] = table[column].to_numpy()
        by.append(f"line by {column}")
    groups = rows.dropna(subset=["x", "y"]).groupby(by, sort=False, observed=True)
    if len(groups) and (groups["name"].nunique(dropna=False) > 1).any():
        raise SimplydataError(
            f'.write_names_on_dots() writes one name at each dot, but some dots of this line stand for several rows '
            f'with different names (the {last.get("show", "average")} of "{y}" at one "{x}").\n'
            f'Use a column with one name for each dot, such as chart.write_names_on_dots("{x}"), or draw every row '
            f'as its own dot with chart.draw_dots(x="{x}", y="{y}").')
    return groups.agg(y=("y", SHOW[last.get("show", "average")]), name=("name", "first")).reset_index()


END_NAME_GAP = 6  # write_names_at_end_of_lines: points between the end of a line and its name


def _names_at_end_of_lines(ctx, colour):
    """Each group's name just right of the last point of its line (matplotlib Axes.annotate), in the line's colour;
    names closer than one line of text are moved apart up and down; the legend goes."""
    import pandas as pd

    from .._stats import SHOW
    from ._helpers import palette_for

    last = ctx.last
    if not last or last.get("kind") != "lines" or not last.get("colour"):
        raise SimplydataError(".write_names_at_end_of_lines() names the lines of the groups, so it needs "
                              'chart.draw_lines(..., colour="a column") before it.')
    ax, table, x, y, group = ctx.ax, last["table"], last["x"], last["y"], last["colour"]
    how = SHOW.get(last.get("show", "average"), "mean")
    from .charts import _level_order

    colours = palette_for(table, group, ctx.settings)
    ends = []
    # each group in the colour its line was drawn in: the lines take their colours in seaborn's order of the groups
    # (numbers sorted), not the order of the rows
    for name, line_colour in zip(_level_order(table, group), colours):
        rows = table[table[group] == name][[x, y]].dropna()
        if rows.empty:
            continue
        points = rows.groupby(x, sort=False)[y].agg(how)
        if pd.api.types.is_numeric_dtype(rows[x]) or pd.api.types.is_datetime64_any_dtype(rows[x]):
            points = points.sort_index()
        end_x = float(np.asarray(ax.xaxis.convert_units([points.index[-1]]), dtype=float)[0])
        ends.append([str(name), end_x, float(points.iloc[-1]), line_colour])
    ax.get_xlim(), ax.get_ylim()  # let matplotlib finish its automatic ranges first
    size = 0.9 * mpl.rcParams["font.size"]
    scale = 72.0 / ctx.fig.dpi
    heights = [ax.transData.transform((ex, ey))[1] * scale for _, ex, ey, _ in ends]
    order = np.argsort(heights)
    placed, shifts = [], [0.0] * len(ends)
    for i in order:  # from the lowest up: each name at least one line of text above the one below it
        want = heights[i]
        if placed and want < placed[-1] + size * 1.15:
            want = placed[-1] + size * 1.15
        shifts[i] = want - heights[i]
        placed.append(want)
    for (text, ex, ey, line_colour), shift in zip(ends, shifts):
        name = ax.annotate(text, xy=(ex, ey), xytext=(END_NAME_GAP, shift), textcoords="offset points",
                           ha="left", va="center", fontsize=size, color=colour or line_colour,
                           annotation_clip=False, zorder=4)
        name.simplydata_part = "name at end of line"
    legend = ax.get_legend()
    if legend is not None:
        legend.remove()
    ctx.store["legend_hidden"] = True
    ctx.store["names_at_end_of_lines"] = [e[0] for e in ends]


def _names_on_dots(ctx, column, colour):
    last = ctx.last
    on_lines = bool(last) and last.get("kind") == "lines" and bool(last.get("all_dots"))  # with_dots=True
    if not last or (last.get("kind") not in NAMED_DOT_KINDS and not on_lines):
        found = last.get("kind") if last else None
        raise SimplydataError(
            ".write_names_on_dots() writes a name next to each dot, but "
            + (f"the last chart type is {found}." if found else "your chart has no dots yet.")
            + '\nUse it after chart.draw_dots(x="hours", y="marks").'
        )
    ax, table = ctx.ax, last["table"]
    if last.get("packed"):  # draw_dots(packed_together=True): each name in its circle (matplotlib gallery 5-6)
        from .gallery_3d_flow import names_in_circles

        if not is_listlike(column) and column not in table.columns:
            raise column_error(column, table.columns)
        return names_in_circles(ctx, list(column) if is_listlike(column) else list(table[column]))
    if on_lines and not is_listlike(column) and column not in table.columns and column in ctx.data.columns:
        # y=["Jan", "Feb"]: the columns were stacked, so each row of the chart's table is there once for each of them
        column = list(ctx.data[column]) * (len(table) // max(len(ctx.data), 1))
    if is_listlike(column):
        names = list(column)
        if len(names) != len(table):
            raise SimplydataError(
                f".write_names_on_dots() got {len(names)} names, but the chart has {len(table)} rows of dots.\n"
                "Give one name for each dot.")
        order = last.get("row_order")
        if order is not None and len(order) == len(names):
            names = [names[i] for i in order]  # the rows were put in order (order_x, months)
    else:
        if column not in table.columns:
            raise column_error(column, table.columns)
        names = list(table[column])

    ax.get_xlim(), ax.get_ylim()  # let matplotlib finish its automatic ranges first
    scale = 72.0 / ctx.fig.dpi  # pixels -> points

    def to_points(xy):
        return ax.transData.transform(xy) * scale

    dots = _dots_drawn(ax, marker_lines="joined" if on_lines else last.get("kind") == "draw_sticks")
    if on_lines:
        points = _dots_of_lines(last, names)
        xs, ys, names = points["x"], points["y"], list(points["name"])
    else:
        xs, ys = table[last["x"]], table[last["y"]]
    centres = np.column_stack([ax.xaxis.convert_units(xs.to_numpy()),
                               ax.yaxis.convert_units(ys.to_numpy())]).astype(float)
    radius = max([r for _, r in dots] + [mpl.rcParams["lines.markersize"] / 2])
    taken = [(px - r, py - r, px + r, py + r) for offsets, r in dots for px, py in to_points(offsets)]
    frame = ax.get_window_extent()
    inside = (frame.x0 * scale, frame.y0 * scale, frame.x1 * scale, frame.y1 * scale)
    size = 0.85 * mpl.rcParams["font.size"]
    gap = radius + NAME_GAP
    back = dict(boxstyle="round,pad=0.1", fc=mpl.rcParams["axes.facecolor"], ec="none", alpha=0.7)
    left_out = 0
    for (px, py), name in zip(centres, names):
        if name is None or (isinstance(name, float) and np.isnan(name)) or not np.isfinite([px, py]).all():
            continue
        text = str(name)
        w, h = _text_size(text, size)
        cx, cy = to_points(np.array([[px, py]]))[0]
        others = [b for b in taken if not (abs((b[0] + b[2]) / 2 - cx) < 1e-6 and abs((b[1] + b[3]) / 2 - cy) < 1e-6)]
        for dx, dy in _PLACES:
            ox, oy = dx * gap, dy * gap
            left = cx + ox - (0 if dx > 0 else w if dx < 0 else w / 2)
            bottom = cy + oy - (0 if dy > 0 else h if dy < 0 else h / 2)
            box = (left, bottom, left + w, bottom + h)
            if left < inside[0] or box[2] > inside[2] or bottom < inside[1] or box[3] > inside[3]:
                continue
            if _overlaps(box, others):
                continue
            name = ax.annotate(text, xy=(px, py), xytext=(ox, oy), textcoords="offset points",
                               ha="left" if dx > 0 else "right" if dx < 0 else "center",
                               va="bottom" if dy > 0 else "top" if dy < 0 else "center",
                               fontsize=size, color=colour or mpl.rcParams["text.color"], zorder=4, bbox=back)
            name.simplydata_part = "name on dot"
            taken.append((box[0] - NAME_ROOM, box[1] - NAME_ROOM, box[2] + NAME_ROOM, box[3] + NAME_ROOM))
            break
        else:
            left_out += 1
    ctx.store["names_left_out"] = ctx.store.get("names_left_out", 0) + left_out
    if left_out:  # one note for the whole picture, however many panels it has
        chart_note("names_on_dots", _names_left_out, left_out)


def _names_left_out(n):
    return (f"Note: {n} name{'s were' if n != 1 else ' was'} left out of this chart (write_names_on_dots), because "
            "there was no free space next to the dot. A bigger chart (chart.set_size(...)) makes room.")


# ---------------------------------------------------------------- the words
def place_choice(step, where, places):
    """where= of write_title_on_top, label_x and label_y: one of the plain places (any capitals)."""
    if isinstance(where, str) and " ".join(where.strip().lower().split()) in places:
        return " ".join(where.strip().lower().split())
    from .._errors import choice_error

    raise choice_error(step, "where", where, list(places))


def _check_text(step, text, example):
    if text is None or (isinstance(text, str) and not text.strip()):
        raise SimplydataError(f".{step}() needs some words, for example {example}")
    return str(text)


class TextWords:
    @friendly
    def write_title_on_top(self: _Same, text, where="middle", gap=None, colour=None, size=None, bold=None,
                           italic=None, edge_colour=None) -> _Same:
        """A title above the chart. chart.write_title_on_top("My class marks")

        where="left" puts it at the left end of the chart, where="right" at the right ("middle" is normal).
        A title longer than the chart goes onto more lines by itself.
        gap=20 leaves 20 points between the title and the chart (matplotlib set_title(pad=20)); colour="red" and
        size=14 (in points) change the title alone: chart.write_title_on_top("Marks", gap=20, colour="red", size=14).
        bold=False writes it in plain letters (bold=True bold), italic=True in sloping letters (matplotlib
        fontweight= and fontstyle="italic"); edge_colour="white" draws a line of that colour round the letters, so
        they stand out on any background (matplotlib patheffects.withStroke).
        """
        where = place_choice("write_title_on_top", where, TITLE_PLACES)
        look = _check_look("write_title_on_top", gap, colour, size, bold, italic, edge_colour)
        self._steps = [step for step in self._steps if step.name != "hide_title"]  # the title is wanted again
        return self._replace("title_top", "text", _title_top, scope="figure", text=str(text), where=where, **look)

    @friendly
    def write_small_title_under_title(self: _Same, text, bold=None, italic=None, edge_colour=None) -> _Same:
        """A smaller line of text under the title (a subtitle). chart.write_small_title_under_title("Class 2A, 2026")

        chart.write_title_on_top("Marks")
        chart.write_small_title_under_title("Class 2A, 2026")
        It goes between the title and the chart, as ggplot2 labs(subtitle=); the title moves up to make room. A line
        longer than the chart goes onto more lines by itself. bold=True, italic=True and edge_colour="white" as in
        write_title_on_top.
        """
        from .mpl_gaps import check_text_style, styled

        style = check_text_style("write_small_title_under_title", bold, italic, edge_colour)
        text = _check_text("write_small_title_under_title", text,
                           'chart.write_small_title_under_title("Class 2A, 2026")')
        titles = [step for step in self._steps if step.name == "title_top"]
        gap = titles[-1].kwargs.get("gap") if titles else None
        # "finish": after write_title_on_top, so the title it moves up is there
        if style:
            return self._replace("small_title_under_title", "finish", styled, scope="figure",
                                 draw=_small_title_under_title, part="small title", style=style, text=text, gap=gap)
        return self._replace("small_title_under_title", "finish", _small_title_under_title, scope="figure",
                             text=text, gap=gap)

    @friendly
    def hide_title(self: _Same) -> _Same:
        """No title above the chart, also one a draw_ word wrote by itself. chart.hide_title()

        The opposite of write_title_on_top(), as hide_legend() is of a legend; write_title_on_top() brings a title
        back. A small title under the title (write_small_title_under_title) stays.
        """
        self._steps = [step for step in self._steps if step.name != "title_top"]
        return self._replace("hide_title", "finish", _hide_title, scope="figure")

    @friendly
    def label_x(self: _Same, text, where="middle", gap=None, colour=None, size=None, bold=None, italic=None,
                edge_colour=None) -> _Same:
        """The name under the x-axis. chart.label_x("Student")

        where="right" puts it at the right end of the axis, where="left" at the left ("middle" is normal):
        chart.label_x("Time (s)", where="right").
        gap=20 leaves 20 points between the name and the axis (matplotlib set_xlabel(labelpad=20)); colour="red"
        and size=14 (in points) change this name alone: chart.label_x("hours", gap=20, colour="red").
        bold=True, italic=True and edge_colour="white" as in write_title_on_top: chart.label_x("hours", italic=True).
        """
        where = place_choice("label_x", where, LABEL_X_PLACES)
        look = _check_look("label_x", gap, colour, size, bold, italic, edge_colour)
        return self._replace("label_x", "text", _label_x, scope="figure", text=str(text), where=where, **look)

    @friendly
    def label_y(self: _Same, text, where="middle", gap=None, colour=None, size=None, bold=None, italic=None,
                edge_colour=None) -> _Same:
        """The name beside the y-axis. chart.label_y("Marks")

        where="top" puts it at the top end of the axis, where="bottom" at the bottom ("middle" is normal).
        gap=20 leaves 20 points between the name and the axis (matplotlib set_ylabel(labelpad=20)); colour= and
        size= (in points) change this name alone: chart.label_y("Marks", gap=20, colour="red", size=14).
        bold=True, italic=True and edge_colour="white" as in write_title_on_top: chart.label_y("Marks", bold=True).
        """
        where = place_choice("label_y", where, LABEL_Y_PLACES)
        look = _check_look("label_y", gap, colour, size, bold, italic, edge_colour)
        return self._replace("label_y", "text", _label_y, scope="figure", text=str(text), where=where, **look)

    @friendly
    def write_caption_at_bottom(self: _Same, text, bold=None, italic=None, edge_colour=None) -> _Same:
        """A small line of text under the whole chart. chart.write_caption_at_bottom("Data from 2026")

        A caption longer than the chart goes onto more lines by itself. bold=True, italic=True and
        edge_colour="white" as in write_title_on_top: chart.write_caption_at_bottom("Data from 2026", italic=True).
        """
        from .mpl_gaps import check_text_style, styled

        style = check_text_style("write_caption_at_bottom", bold, italic, edge_colour)
        text = _check_text("write_caption_at_bottom", text, 'chart.write_caption_at_bottom("Data from 2026")')
        # "finish": runs after label_x, so it knows whether there is a shared x label to go under
        if style:
            return self._replace("caption_bottom", "finish", styled, scope="figure", draw=_caption_bottom,
                                 part="caption", style=style, text=text)
        return self._replace("caption_bottom", "finish", _caption_bottom, scope="figure", text=text)

    @friendly(renamed={"arrow": "with_arrow"})
    def write_note(self: _Same, text, x=None, y=None, with_arrow=False, where=None, with_box=False,
                   with_curved_arrow=False, across_chart=False, z=None, colour=None, bold=None, italic=None,
                   edge_colour=None) -> _Same:
        """A note on the chart at a place x, y. chart.write_note("Biggest", x=2024, y=49)

        with_arrow=True puts the note a little away, with an arrow pointing at x, y;
        with_curved_arrow=True makes the arrow bend.
        On bar charts x can be a name: chart.write_note("Best", x="Ben", y=90) on bars of names.
        where="top left" puts the note at a fixed place in the chart instead of at x, y: "top left",
        "top right", "bottom left", "bottom right", "top", "bottom", "left", "right" or "middle",
        for example chart.write_note("n = 30", where="top left").
        with_box=True draws a frame round the note.
        across_chart=True writes the note big, faint and slanted across the middle of the chart, as a
        watermark: chart.write_note("DRAFT", across_chart=True).
        On a round chart (draw_polar), x is the angle, in the chart's own turn (degrees, hours ...), and y the
        distance from the middle. A note longer than the chart goes onto more lines by itself.
        On a 3D chart give the height too: chart.write_note("top", x=0, y=0, z=1).
        colour="teal" writes the note in that colour, as on label_x: chart.write_note("Peak", x=3, y=9,
        colour="teal") (matplotlib text(color=)). bold=True, italic=True and edge_colour="white" as in
        write_title_on_top: chart.write_note("Peak", x=3, y=9, edge_colour="white").
        """
        text = _check_text("write_note", text, 'chart.write_note("Highest!", x=5, y=98)')
        if colour is not None:
            from .look import check_colour

            check_colour(colour, "write_note")
        tint = {} if colour is None else {"colour": colour}
        from .mpl_gaps import check_text_style

        style = check_text_style("write_note", bold, italic, edge_colour)
        if style:
            tint["style"] = style
        for name, value in (("with_box", with_box), ("with_curved_arrow", with_curved_arrow),
                            ("across_chart", across_chart)):
            if not isinstance(value, bool):
                raise SimplydataError(f".write_note() needs {name}=True or {name}=False, not {value!r}.")
        if z is not None:  # a note at x, y, z in a 3D chart (matplotlib gallery batches 5-6)
            if where is not None or with_arrow or with_curved_arrow or across_chart:
                raise SimplydataError("write_note(z=) puts the note at x, y, z in a 3D chart, so it takes no where=, "
                                      "with_arrow=, with_curved_arrow= or across_chart=.")
            for name, v in (("x", x), ("y", y), ("z", z)):
                if v is None or isinstance(v, bool) or not isinstance(v, numbers.Real):
                    raise SimplydataError(f'.write_note(z=) needs numbers for x=, y= and z=, for example '
                                          f'chart.write_note("top", x=0, y=0, z=1); {name}= is {v!r}.')
            return self._add("note", "extra", _note, **tint, text=text, x=x, y=y, arrow=False, box=with_box, z=z)
        if across_chart:
            if x is not None or y is not None or where is not None:
                raise SimplydataError(".write_note(across_chart=True) writes the note across the middle of the "
                                      "chart, so it takes no place: leave out x=, y= and where=.")
            if with_arrow or with_curved_arrow or with_box:
                raise SimplydataError(".write_note(across_chart=True) writes big, faint text with no arrow and no "
                                      "frame: leave out with_arrow=, with_curved_arrow= and with_box=.")
            return self._add("note", "extra", _note, **tint, text=text, x=None, y=None, arrow=False, across=True)
        if where is None and self._settings.get("projection") == "3d":
            raise SimplydataError('write_note on a 3D chart needs the height too: x=, y= and z=, for example '
                                  'chart.write_note("top", x=0, y=0, z=1); or where="top left" for a fixed place.')
        if where is not None:
            if x is not None or y is not None:
                raise SimplydataError('.write_note() takes a place by x= and y=, or by where=, not both. For example '
                                      'chart.write_note("n = 30", where="top left").')
            if with_arrow or with_curved_arrow:
                raise SimplydataError(".write_note() draws an arrow to a point x, y; a note at where= has no point "
                                      "to point at. Give x= and y= for an arrow.")
            self._check_choice("write_note", "where", where, list(NOTE_PLACES))
            return self._add("note", "extra", _note, **tint, text=text, x=None, y=None, arrow=False, where=where,
                             box=with_box)
        if x is None or y is None:
            raise SimplydataError(
                '.write_note() needs a place: x= and y=, for example chart.write_note("Highest!", x=5, y=98).')
        for name, v in (("x", x), ("y", y)):
            ok = isinstance(v, (numbers.Real, str)) or hasattr(v, "year")  # numbers, names, dates
            if isinstance(v, bool) or not ok:
                raise SimplydataError(
                    f'.write_note() needs a number for {name}=, not {v!r}. For example chart.write_note("Highest!", x=5, y=98).')
        if not isinstance(with_arrow, bool):
            raise SimplydataError(".write_note() needs with_arrow=True or with_arrow=False.")
        return self._add("note", "extra", _note, **tint, text=text, x=x, y=y, arrow=with_arrow or with_curved_arrow,
                         box=with_box, curved=with_curved_arrow)

    @friendly(renamed={"decimals": "with_decimals"})
    def write_numbers_on_bars(self: _Same, style=None, with_decimals=0, starting_with=None,
                              ending_with=None) -> _Same:
        """Write the value of each bar on it. chart.write_numbers_on_bars() · with_decimals=1 shows 12.5

        The numbers are written as the ticks are (write_ticks_x_as): "thousands" (12,500, the normal), "percent"
        (25 %, for values that are percents) or "short numbers" (12.5 k, 3.4 M); starting_with="$" and
        ending_with=" kg" write a sign or unit with every number (matplotlib bar_label(fmt=)):
          chart.write_numbers_on_bars("thousands", ending_with=" kg")
        """
        if isinstance(style, numbers.Integral) and not isinstance(style, bool):  # write_numbers_on_bars(1): decimals
            style, with_decimals = None, style
        if isinstance(with_decimals, bool) or not isinstance(with_decimals, numbers.Integral) or not 0 <= with_decimals <= 6:
            raise SimplydataError(
                ".write_numbers_on_bars() needs a whole number from 0 to 6 for with_decimals=, "
                "for example chart.write_numbers_on_bars(with_decimals=1).")
        if style is not None:
            plain = " ".join(str(style).strip().lower().split())
            plain = {"engineering": "short numbers"}.get(plain, plain)
            self._check_choice("write_numbers_on_bars", "style", plain, list(BAR_NUMBER_FORMATS))
            style = plain
        for name, value in (("starting_with", starting_with), ("ending_with", ending_with)):
            if value is not None and not isinstance(value, str):
                raise SimplydataError(f'{name}= is the text written with every number, such as {name}="$", not '
                                      f"{value!r}.")
        more = {k: v for k, v in (("style", style), ("starting_with", starting_with), ("ending_with", ending_with))
                if v is not None}
        return self._replace("numbers_on_bars", "extra", _numbers_on_bars, decimals=int(with_decimals), **more)

    @friendly
    def write_names_on_dots(self: _Same, column, colour=None) -> _Same:
        """Write a name next to each dot. chart.write_names_on_dots("name")
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        column is the column whose words are written (or a list: one name for each dot).
        Each name goes where it covers no other name or dot: right of its dot, else left,
        above, below or in a corner. A name with no free place is left out, and a line says
        how many; a bigger chart (chart.set_size(...)) makes room.
        colour="grey" writes the names in that colour.
        After chart.draw_sticks(...) it names the dot on top of each stick (an event timeline), and after
        chart.draw_lines(..., with_dots=True) the dots on the lines.
        """
        if column is None or isinstance(column, bool) or not (isinstance(column, str) or is_listlike(column)):
            raise SimplydataError(
                f'.write_names_on_dots() needs a column of names, for example chart.write_names_on_dots("name"), not {column!r}.')
        if isinstance(column, str) and column not in self._data.columns:
            raise column_error(column, self._data.columns)
        if colour is not None and not (isinstance(colour, str) and mpl.colors.is_color_like(colour)):
            raise SimplydataError(
                f'.write_names_on_dots() does not know the colour {colour!r}. Use a name such as "grey" or "black".')
        draws = [s for s in self._steps if s.phase == PHASES["draw"] and s.name != "band"]
        if draws and draws[-1].name == "lines":
            options = draws[-1].kwargs
            if "dots_every" in options or "colour_along" in options:
                option = "with_dots_every=" if "dots_every" in options else "colour_changes_with="
                raise SimplydataError(
                    f".write_names_on_dots() names every dot of a line, which draw_lines({option}) does not give it. "
                    "Use draw_lines(..., with_dots=True) alone, or draw the dots after the line:\n"
                    'chart.draw_dots(x="hours", y="marks").write_names_on_dots("name")')
            if not options.get("dots"):
                raise SimplydataError(
                    ".write_names_on_dots() writes a name next to each dot, but the last chart type is lines, drawn "
                    "without dots.\nUse it after chart.draw_lines(..., with_dots=True).")
        elif draws and draws[-1].name not in NAMED_DOT_KINDS:
            raise SimplydataError(
                f".write_names_on_dots() writes a name next to each dot, but the last chart type is {draws[-1].name}.\n"
                'Use it after chart.draw_dots(x="hours", y="marks") or chart.draw_sticks(x="date", y="height").')
        # "text" phase: after set_range_x/set_range_y, so free places are found on the final axes
        return self._replace("names_on_dots", "text", _names_on_dots, column=column, colour=colour)

    @friendly
    def write_names_at_end_of_lines(self: _Same, colour=None) -> _Same:
        """Write the name of each line at its right end, in the line's colour, instead of a legend.
        chart.write_names_at_end_of_lines() (with chart.draw_lines(x="month", y="temperature", colour="city") on
        sdata.get_example("weather"))

        Each name goes just right of the last point of its line; names that would cover each other are moved
        apart up and down. The legend is taken away, since the names say the same. colour="black" writes all the
        names in that colour.
        """
        if colour is not None and not (isinstance(colour, str) and mpl.colors.is_color_like(colour)):
            raise SimplydataError(f'.write_names_at_end_of_lines() does not know the colour {colour!r}. Use a name '
                                  'such as "grey" or "black".')
        draws = [s for s in self._steps if s.phase == PHASES["draw"] and s.name != "band"]
        if draws and (draws[-1].name != "lines" or not draws[-1].kwargs.get("colour")):
            raise SimplydataError(".write_names_at_end_of_lines() names the lines of the groups, so it needs "
                                  'chart.draw_lines(..., colour="a column") just before it, for example '
                                  'chart.draw_lines(x="month", y="temperature", colour="city").')
        return self._replace("names_at_end_of_lines", "text", _names_at_end_of_lines, colour=colour)

    @friendly
    def use_font_size(self: _Same, size=None, title=None, ticks=None) -> _Same:
        """Make all the text bigger or smaller. chart.use_font_size(14) (normal is 12)

        title=16 sets the size of the title and ticks=10 the numbers and names along the axes,
        whatever the size of the rest: chart.use_font_size(12, title=16, ticks=10). Each size you
        give replaces the one given before.
        """
        if size is None and title is None and ticks is None:
            raise SimplydataError(".use_font_size() needs a size, for example chart.use_font_size(14) or "
                                  "chart.use_font_size(title=16).")
        sizes = {}
        for name, value, key in (("size", size, "font_size"), ("title", title, "title_size"),
                                 ("ticks", ticks, "ticks_size")):
            if value is None:
                continue
            option = "" if name == "size" else f" for {name}="
            if isinstance(value, bool) or not isinstance(value, numbers.Real) or value <= 0:
                raise SimplydataError(
                    f".use_font_size() needs a number bigger than 0{option}, not {value!r}. "
                    "For example chart.use_font_size(14).")
            if not 4 <= value <= 60:
                raise SimplydataError(
                    f"Font size {value}{option} is very {'small' if value < 4 else 'big'}. "
                    "Try a number between 8 and 24, for example chart.use_font_size(14).")
            sizes[key] = float(value)
        return self._set(**sizes)

    @friendly
    def use_font(self: _Same, name) -> _Same:
        """The font for all the text on the chart. chart.use_font("DejaVu Serif")

        Any font installed on your computer, such as "Arial" or "Times New Roman", or a
        kind of font: "serif", "sans-serif" (normal) or "monospace". If the font is not
        installed, the message lists the installed fonts with a similar name.
        A font file works too, with no installing: chart.use_font("fonts/MyFont.ttf") (.ttf, .otf or .ttc).
        "LaTeX" sets all the text with LaTeX, the program papers are written in, so the chart matches a paper
        written in it; LaTeX must be installed on the computer.
        """
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(
                f'.use_font() needs the name of a font, for example chart.use_font("Arial"), not {name!r}.')
        name = name.strip()
        if name.lower() == "latex":
            need_latex()
            return self._set(latex=True, font_name=None, font_file=None)
        if name.lower().endswith(FONT_FILE_ENDS):
            from pathlib import Path

            from .._style import font_file_name

            path = Path(name)
            if not path.is_file():
                raise SimplydataError(f'.use_font() cannot find the font file "{name}". Check the folder and the '
                                      "name, for example chart.use_font(\"fonts/MyFont.ttf\").")
            try:
                family = font_file_name(str(path.resolve()))
            except (OSError, RuntimeError, ValueError) as exc:
                raise SimplydataError(f'.use_font() could not read the font file "{name}": {exc}') from None
            return self._set(font_name=family, font_file=str(path.resolve()), latex=False)
        return self._set(font_name=installed_font(name), font_file=None, latex=False)

