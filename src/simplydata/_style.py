"""The looks a chart can have. "paper" is the default."""

from __future__ import annotations

from contextlib import contextmanager

import matplotlib

# Okabe-Ito colours: safe for people with colour blindness and clear in print.
COLOURS = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#000000"]

_BASE = {
    "axes.prop_cycle": matplotlib.cycler(color=COLOURS),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.5,
    "legend.frameon": False,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 13,
    "axes.labelweight": "bold",
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 11,
    "lines.linewidth": 2.0,
    "lines.markersize": 7,
    "image.cmap": "viridis",
    # Fonts kept as real text in saved files (decision D6, 2026-11-25): TrueType (Type 42) inside .pdf and .eps,
    # which journal checkers accept (they refuse matplotlib's own Type 3), and text that stays text in .svg
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
}

STYLES = {
    "paper": {},
    "school": {
        "font.size": 15,
        "axes.titlesize": 18,
        "axes.labelsize": 16,
        "xtick.labelsize": 14,
        "ytick.labelsize": 14,
        "legend.fontsize": 14,
        "lines.linewidth": 3.0,
        "lines.markersize": 10,
        "axes.linewidth": 1.5,
    },
    "presentation": {
        "font.size": 16,
        "axes.titlesize": 20,
        "axes.labelsize": 18,
        "xtick.labelsize": 15,
        "ytick.labelsize": 15,
        "legend.fontsize": 15,
        "lines.linewidth": 3.0,
    },
    "dark": {
        "figure.facecolor": "#1e1e1e",
        "axes.facecolor": "#1e1e1e",
        "savefig.facecolor": "#1e1e1e",
        "axes.edgecolor": "#dddddd",
        "axes.labelcolor": "#eeeeee",
        "text.color": "#eeeeee",
        "xtick.color": "#dddddd",
        "ytick.color": "#dddddd",
        "grid.color": "#555555",
        "axes.prop_cycle": matplotlib.cycler(
            color=["#56B4E9", "#E69F00", "#009E73", "#F0E442", "#CC79A7", "#D55E00", "#0072B2", "#FFFFFF"]
        ),
    },
    # For print in black and white (charts phase, batch 1): greys between about 25 % and 75 % lightness, so that
    # no fill is black and no line nearly white, with black edges round fills. The groups also differ in a second
    # way, set while drawing (simplydata.words.second_cues): patterns in black or white (whichever shows) on bars,
    # boxes, violins, areas and pies, dashes on lines and density curves, shapes on dots; colour maps (heat maps,
    # contour maps, surfaces) run in greys
    "black and white": {
        "axes.prop_cycle": matplotlib.cycler(
            color=["#404040", "#bfbfbf", "#808080", "#5a5a5a", "#a6a6a6", "#737373"]
        ),
        "patch.edgecolor": "black",
        "image.cmap": "Greys",
        "hatch.linewidth": 0.8,
    },
}

_FONT_KEYS = ("font.size", "axes.titlesize", "axes.labelsize", "xtick.labelsize", "ytick.labelsize", "legend.fontsize")

# use_style("hand drawn"): matplotlib's xkcd look (pyplot.xkcd); its other name "xkcd" means the same (matplotlib
# gallery batch 3, approved by Manish 2026-11-29)
HAND_DRAWN = "hand drawn"
HAND_DRAWN_NAMES = {"hand drawn", "xkcd"}
# what simplydata keeps under every style: fonts kept as real text in saved files, and a page trimmed to what is drawn
_OUTPUT_KEYS = ("savefig.bbox", "pdf.fonttype", "ps.fonttype", "svg.fonttype")


def matplotlib_style_names() -> list:
    """matplotlib's own style sheets ("ggplot", "fivethirtyeight", "bmh", "Solarize_Light2", "petroff10" ...), which
    use_style() also takes as they are (matplotlib.style.library)."""
    import matplotlib.style

    return sorted(matplotlib.style.library)


_HAND_DRAWN_RC: dict = {}


def _hand_drawn_rc() -> dict:
    """The settings pyplot.xkcd() makes, read from matplotlib itself (on matplotlib's own defaults; once)."""
    import matplotlib.pyplot as plt

    if _HAND_DRAWN_RC:
        return dict(_HAND_DRAWN_RC)
    with matplotlib.rc_context():
        matplotlib.rcdefaults()
        before = dict(matplotlib.rcParams)
        with plt.xkcd():
            after = dict(matplotlib.rcParams)
    _HAND_DRAWN_RC.update({k: v for k, v in after.items() if before.get(k) != v})
    return dict(_HAND_DRAWN_RC)


def _other_style_rc(name: str) -> dict:
    """A matplotlib style sheet or the hand-drawn look as matplotlib gives it: matplotlib's own defaults for what
    simplydata's look changes, then the style's settings (as pyplot.style.use(name) on a fresh session); only the
    file settings stay simplydata's (real text in .pdf, .eps and .svg files)."""
    import matplotlib.style

    rc = {k: matplotlib.rcParamsDefault[k] for k in _BASE}
    rc.update(_hand_drawn_rc() if name == HAND_DRAWN else dict(matplotlib.style.library[name]))
    # after the style: some sheets ("classic", "fivethirtyeight") set these too, and simplydata's must win
    rc.update({k: _BASE[k] for k in _OUTPUT_KEYS})
    return rc


def _points(rc, key):
    """A font size in points: matplotlib's "large", "x-small" ... are parts of font.size."""
    from matplotlib.font_manager import font_scalings

    value = rc[key]
    if isinstance(value, str):
        return font_scalings[value] * float(rc["font.size"])
    return float(value)


def font_file_name(path: str) -> str:
    """use_font("fonts/MyFont.ttf"): the font in the file is added to matplotlib's fonts (font_manager.addfont, as
    the gallery's "Using ttf font files"), and its own name is given back."""
    from matplotlib import font_manager

    if path not in {f.fname for f in font_manager.fontManager.ttflist}:
        font_manager.fontManager.addfont(path)
    return font_manager.FontProperties(fname=path).get_name()


# sdata.use_style(...) and sdata.use_colours(...) (missing-pieces names, D3, approved by Manish 2026-11-30): the look
# of every chart made after them in this script (matplotlib plt.style.use and rcParams, seaborn set_theme and
# set_palette). Each new chart starts from these settings; a chart's own use_style / use_colours still wins.
SCRIPT = {}


def script_settings() -> dict:
    """The settings a new chart starts with, from sdata.use_style and sdata.use_colours (copies)."""
    return {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in SCRIPT.items()}


def rc_for(settings: dict) -> dict:
    style = settings.get("style", "paper")
    if style in STYLES:
        rc = dict(_BASE)
        rc.update(STYLES[style])
    else:  # a matplotlib style sheet, or the hand-drawn look
        rc = _other_style_rc(style)
    if settings.get("matplotlib_settings"):  # sdata.use_style({...}) or a .mplstyle file: on top of the look
        rc.update(settings["matplotlib_settings"])
    size = settings.get("font_size")
    if size:
        # every size in points on the look's own font.size first ("large" is a part of it), then all scaled
        # together, so a size given as a part of font.size is not scaled twice
        points = {key: _points(rc, key) for key in _FONT_KEYS}
        scale = size / points["font.size"]
        for key in _FONT_KEYS:
            rc[key] = points[key] * scale
    if settings.get("title_size"):  # use_font_size(title=) (charts phase, batch 2)
        rc["axes.titlesize"] = settings["title_size"]
    if settings.get("ticks_size"):  # use_font_size(ticks=)
        rc["xtick.labelsize"] = rc["ytick.labelsize"] = settings["ticks_size"]
    if settings.get("font_file"):  # use_font("x.ttf"): the font is added again in a new session
        font_file_name(settings["font_file"])
    if settings.get("font_name"):
        rc["font.family"] = settings["font_name"]
    if settings.get("latex"):  # use_font("LaTeX"): all the text set by LaTeX (rcParams["text.usetex"])
        rc["text.usetex"] = True
    if settings.get("grid") is False:
        rc["axes.grid"] = False
    elif settings.get("grid") is True:
        rc["axes.grid"] = True
        rc["axes.grid.axis"] = "both"
    return rc


@contextmanager
def context(settings: dict):
    with matplotlib.rc_context(rc_for(settings)), one_letter_colours(settings.get("one_letter_colours")):
        yield


@contextmanager
def one_letter_colours(palette):
    """use_style(one_letter_colours=): seaborn set_color_codes while this chart is drawn; matplotlib's own letters come
    back afterwards, so other charts keep them (set_color_codes itself changes them for the whole session)."""
    if palette is None:
        yield
        return
    import matplotlib.colors as mcolors
    import seaborn as sns

    kept = {code: mcolors.colorConverter.colors[code] for code in "bgrmyck"}
    try:
        sns.set_color_codes(palette)
        yield
    finally:
        mcolors.colorConverter.colors.update(kept)
        mcolors.colorConverter.cache.clear()


def letters_as_codes(settings: dict) -> dict:
    """The chart's settings with the one-letter colours of use_colour and use_colours written as the colour codes
    seaborn set_color_codes gives them (so a picture saved later keeps them)."""
    import matplotlib.colors as mcolors

    out = dict(settings)
    with one_letter_colours(settings["one_letter_colours"]):
        def code(c):
            return mcolors.to_hex(c) if isinstance(c, str) and len(c) == 1 and c in "bgrmyck" else c

        if out.get("colour") is not None:
            out["colour"] = code(out["colour"])
        if out.get("colours"):
            out["colours"] = [code(c) for c in out["colours"]]
    return out


def palette(settings: dict | None = None) -> list:
    """The colour set for the chart's style ("dark" has its own brighter set)."""
    name = (settings or {}).get("style", "paper")
    if name in STYLES:
        cycle = STYLES[name].get("axes.prop_cycle", _BASE["axes.prop_cycle"])
    else:  # a matplotlib style sheet keeps its own colours
        cycle = _other_style_rc(name)["axes.prop_cycle"]
    return list(cycle.by_key()["color"])
