"""sdata.use_style(...) and sdata.use_colours(...): one look for every chart made after them in this script.

Missing-pieces names, D3 (approved by Manish 2026-11-30): the chart words use_style and use_colours on sdata, as
matplotlib plt.style.use(...) / rcParams and seaborn set_theme(...) / set_palette(...) set the look of every later
figure. The names and values are the chart words' own (a throwaway chart checks them), so a name a chart takes is a
name sdata takes. A chart's own use_style / use_colours still changes that chart, and sdata.use_style(None) goes back
to simplydata's look. use_style also takes a dict of matplotlib settings and a .mplstyle file.
"""

from __future__ import annotations

from pathlib import Path

from . import _style
from ._errors import SimplydataError, friendly


def _say(line: str):
    print(line + " A chart's own use_style or use_colours still changes that chart; sdata.use_style(None) goes "
                 "back to simplydata's look.")


def _matplotlib_settings(given, where: str) -> dict:
    """A dict of matplotlib settings, each checked by matplotlib itself (rcParams' own checks)."""
    import matplotlib

    checked = {}
    for key, value in given.items():
        if key not in matplotlib.rcParams:
            from ._errors import suggest

            guess = suggest(str(key), list(matplotlib.rcParams), n=1)
            raise SimplydataError(f"{where}: matplotlib has no setting {key!r}."
                                  + (f' Did you mean "{guess[0]}"?' if guess else ""))
        try:
            checked[key] = matplotlib.rcParams.validate[key](value)
        except (ValueError, TypeError) as exc:
            raise SimplydataError(f"{where}: matplotlib does not take {value!r} for {key!r} ({exc}).") from None
    return checked


@friendly(others={"colour_letters": "one_letter_colours"})
def use_style(name=None, one_letter_colours=None):
    """One look for every chart from now on in this script. sdata.use_style("presentation")

    The same looks as chart.use_style(...): "paper" (simplydata's own), "school", "presentation", "dark", "black and
    white", "hand drawn" and matplotlib's style sheets ("ggplot" ...), as matplotlib plt.style.use("ggplot") and
    seaborn set_theme(). A dict of matplotlib settings changes those settings on every chart, as rcParams does:
    sdata.use_style({"axes.grid": True, "lines.linewidth": 3}); a matplotlib style file works too:
    sdata.use_style("my_look.mplstyle"). one_letter_colours="seaborn" (with a style's name) makes the
    one-letter colours "b", "g", "r", "m", "y", "c" and "k" seaborn's softer colours, as on chart.use_style().
    sdata.use_style(None) goes back to simplydata's look (and colours) for the
    charts made after it. A chart's own chart.use_style(...) still changes that chart only.
    name= is the first thing in the brackets: the name of a look, a style file, a dict of settings, or None.
    one_letter_colours="seaborn" makes the colours "b", "g", "r" ... seaborn's softer
    ones, as chart.use_style does.
    """
    if name is None:
        if one_letter_colours is not None:
            raise SimplydataError("sdata.use_style(None) goes back to simplydata's look, so it takes no "
                                  "one_letter_colours=.")
        _style.SCRIPT.clear()
        print("Every chart from now on in this script has simplydata's own look and colours again.")
        return None
    if isinstance(name, dict):
        if one_letter_colours is not None:
            raise SimplydataError("one_letter_colours= goes with a style name, such as sdata.use_style(\"school\", "
                                  "one_letter_colours=\"seaborn\").")
        settings = _matplotlib_settings(name, "sdata.use_style({...})")
        _style.SCRIPT["matplotlib_settings"] = {**_style.SCRIPT.get("matplotlib_settings", {}), **settings}
        _say(f"Every chart from now on in this script uses these {len(settings)} matplotlib setting"
             f"{'s' if len(settings) != 1 else ''} ({', '.join(settings)}), as matplotlib rcParams.")
        return None
    if isinstance(name, (str, Path)) and str(name).lower().endswith(".mplstyle"):
        import matplotlib

        if not Path(name).is_file():
            raise SimplydataError(f"sdata.use_style(\"{name}\"): there is no such style file here.")
        found = dict(matplotlib.rc_params_from_file(str(name), use_default_template=False))
        settings = _matplotlib_settings(found, f'sdata.use_style("{name}")')
        _style.SCRIPT["matplotlib_settings"] = {**_style.SCRIPT.get("matplotlib_settings", {}), **settings}
        _say(f"Every chart from now on in this script uses the {len(settings)} settings of {Path(name).name}, as "
             "matplotlib plt.style.use(file).")
        return None
    from .chart import Chart

    trial = Chart()
    trial.use_style(name, one_letter_colours)  # checks the name as the chart word does
    _style.SCRIPT["style"] = trial._settings["style"]
    if trial._settings.get("one_letter_colours") is not None:
        _style.SCRIPT["one_letter_colours"] = trial._settings["one_letter_colours"]
    else:
        _style.SCRIPT.pop("one_letter_colours", None)
    _say(f'Every chart from now on in this script uses the style "{trial._settings["style"]}" (as matplotlib '
         "plt.style.use and seaborn set_theme).")
    return None


@friendly
def use_colours(*names, how_many=None, from_colour_list=None):
    """Your own colours for the groups of every chart from now on in this script. sdata.use_colours("Set2")

    The same colours as chart.use_colours(...): colour names in order, a named set ("Set2", "tab10", "colour-blind
    safe" ...), how_many= colours from a colour scale, or from_colour_list= (as seaborn set_palette and matplotlib's
    colour cycle in rcParams). sdata.use_style(None) goes back to simplydata's colours.
    """
    from .chart import Chart

    trial = Chart()
    trial.use_colours(*names, how_many=how_many, from_colour_list=from_colour_list)  # checked as the chart word does
    colours = list(trial._settings["colours"])
    _style.SCRIPT["colours"] = colours
    shown = ", ".join(str(c) for c in colours[:6]) + (" ..." if len(colours) > 6 else "")
    _say(f"Every chart from now on in this script gives its groups these {len(colours)} colours in order ({shown}), as "
         "seaborn set_palette.")
    return None
