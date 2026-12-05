"""matplotlib gaps (2026-12-05): the options existing chart words took with a sibling's name and meaning, read back as
data on real, published datasets (R's datasets package: mtcars and Seatbelts).

As in cases_underneath_gallery_5_6.py, the simplydata side draws with simplydata words, and both sides read what was
drawn with the same chart_facts() the tests use (no simplydata word reads a shape, a colour norm or a layout pad yet);
each fact is turned into how many numbers it holds and their total (numbers_in), so every corner, tick and setting is
compared. The library side draws the same job with matplotlib itself.
"""

from __future__ import annotations

import textwrap

FACTS = "import matplotlib.colors as mcolors\nfrom simplydata._underneath.check import chart_facts\nimport numpy as np\n"
LIBRARY = ("import matplotlib.pyplot as plt\nimport matplotlib.colors as mcolors\nimport numpy as np\n"
           "import pandas as pd\nfrom simplydata._underneath.check import chart_facts\n")
NUMBERS_IN = """
    def numbers_in(fact):
        found = []
        def walk(v):
            if isinstance(v, str) or v is None:
                return
            if isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool):
                found.append(float(v))
            elif hasattr(v, "__len__") or hasattr(v, "__iter__"):
                for part in (np.asarray(v, dtype=object).ravel() if isinstance(v, np.ndarray) else v):
                    walk(part)
        walk(fact)
        found = np.asarray(found, dtype=float)
        return len(found), float(np.nansum(found))
"""
FLAT = """
    fig, ax = plt.subplots()
    ax.scatter(data["wt"], data["mpg"])
"""
POLAR = """
    fig = plt.figure()
    ax = fig.add_subplot(projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
"""
SB_GRID = """
    wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled", aggfunc="mean")
    fig, ax = plt.subplots()
"""


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def _read(*facts: str, extra: str = "") -> str:
    items = [f'"{fact} numbers": numbers_in(f["{fact}"])[0], "{fact} total": numbers_in(f["{fact}"])[1]'
             for fact in facts]
    return "{" + ", ".join(items + ([extra] if extra else [])) + "}"


def _ours(build: str, *facts: str, extra: str = "") -> str:
    return _code(FACTS, NUMBERS_IN, build, """
        # no simplydata word reads these facts yet
        fig = chart._render()
        ax = fig.axes[0]
        f = chart_facts(ax)
    """, _read(*facts, extra=extra))


def _library(axes: str, drawing: str, *facts: str, extra: str = "") -> str:
    return _code(LIBRARY, NUMBERS_IN, axes, drawing, "f = chart_facts(ax)", _read(*facts, extra=extra))


def _case(Case, word, title, dataset, ours, parent, label, option=""):
    return Case(word, title, dataset, "real data", ours=ours, parent=parent, parent_label=label,
                parent_tolerance=1e-9, option=option)


MT = 'chart = sdata.chart(data).draw_dots(x="wt", y="mpg")'
SB_ANGLE = """
    table = sdata.table(data)
    table.add_column("angle", "(month_of_year - 1) * 30")
"""
SB_ANGLE_LIB = 'theta = np.deg2rad((data["month_of_year"] - 1) * 30)\nax.scatter(theta, data["DriversKilled"], zorder=3)'
NOTE_RGB = '"note red": float(mcolors.to_rgb(ax.texts[0].get_color())[0]), ' \
           '"note green": float(mcolors.to_rgb(ax.texts[0].get_color())[1]), ' \
           '"note blue": float(mcolors.to_rgb(ax.texts[0].get_color())[2])'
TICK_HOURS = '"ticks written in tonnes": sum(1 for t in f["ticks"][0] if t.endswith(" t")), ' \
             '"their numbers": sum(float(t[:-2]) for t in f["ticks"][0] if t.endswith(" t"))'


def cases(Case):
    return [
        _case(Case, "start_again", "mtcars: fuel use by weight with a title, started again and drawn by horsepower",
              "mtcars", _ours(_code(MT, 'chart.write_title_on_top("Fuel use")', "chart.start_again()",
                                    'chart.draw_dots(x="hp", y="mpg")'), "dots"),
              _library("fig, ax = plt.subplots()", """
                ax.scatter(data["wt"], data["mpg"])
                ax.set_title("Fuel use")
                ax.cla()
                ax.scatter(data["hp"], data["mpg"])
              """, "dots"), "matplotlib Axes.cla"),
        _case(Case, "write_note", "mtcars: a note in teal at the heaviest car", "mtcars",
              _ours(_code(MT, 'chart.write_note("heaviest", x=5.424, y=10.4, colour="teal")'), "dots",
                    extra=NOTE_RGB.replace("ax.texts[0]", "[t for t in ax.texts if t.get_text()][0]")),
              _library(FLAT, 'ax.annotate("heaviest", xy=(5.424, 10.4), color="teal")', "dots",
                       extra=NOTE_RGB), "matplotlib Axes.annotate(color=)", option="colour="),
        _case(Case, "draw_polar", "Seatbelts: drivers killed round the year, the middle 0.3 of the radius empty",
              "Seatbelts", _ours(_code(SB_ANGLE, 'chart = sdata.chart(table).draw_polar(angle="angle", '
                                                 'distance="DriversKilled", full_turn=360, hole=0.3)'),
                                 "dots", extra='"origin": float(ax.get_rorigin()), "rmin": float(ax.get_rmin()), '
                                               '"rmax": float(ax.get_rmax())'),
              _library(POLAR, _code(SB_ANGLE_LIB, """
                low, high = ax.get_rmin(), ax.get_rmax()
                ax.set_rorigin(low - 0.3 / (1 - 0.3) * (high - low))
              """), "dots", extra='"origin": float(ax.get_rorigin()), "rmin": float(ax.get_rmin()), '
                                 '"rmax": float(ax.get_rmax())'),
              "matplotlib PolarAxes.set_rorigin", option="hole="),
        _case(Case, "put_ticks_x", "Seatbelts: drivers killed round the year, ticks at the four quarters (degrees)",
              "Seatbelts", _ours(_code(SB_ANGLE, 'chart = sdata.chart(table).draw_polar(angle="angle", '
                                                 'distance="DriversKilled", full_turn=360)',
                                       'chart.put_ticks_x(0, 90, 180, 270, labels=["Jan", "Apr", "Jul", "Oct"])',
                                       "chart.set_range_x(0, 330)"), "tick_places", "limits"),
              _library(POLAR, _code(SB_ANGLE_LIB, """
                ax.set_thetagrids([0, 90, 180, 270], labels=["Jan", "Apr", "Jul", "Oct"])
                ax.set_thetalim(0, np.deg2rad(330))
              """), "tick_places", "limits"), "matplotlib PolarAxes.set_thetagrids + set_thetalim",
              option="on a round chart"),
        _case(Case, "draw_circle", "mtcars: a ring round the average car (weight, fuel use)", "mtcars",
              _ours(_code(MT, "chart.draw_circle(centre=[3.21725, 20.090625], radius=1, hole=0.5)"), "shapes"),
              _library(FLAT, """
                from matplotlib.patches import Annulus
                ax.add_patch(Annulus((3.21725, 20.090625), 1, 0.5))
              """, "shapes"), "matplotlib patches.Annulus", option="hole="),
        _case(Case, "draw_circle", "mtcars: a quarter arc and a slice round the average car", "mtcars",
              _ours(_code(MT, "chart.draw_circle(centre=[3.21725, 20.090625], radius=1, between=[0, 90], hollow=True)",
                          "chart.draw_circle(centre=[3.21725, 20.090625], radius=2, between=[180, 270])"), "shapes"),
              _library(FLAT, """
                from matplotlib.patches import Arc, Wedge
                ax.add_patch(Arc((3.21725, 20.090625), 2, 2, theta1=0, theta2=90))
                ax.add_patch(Wedge((3.21725, 20.090625), 2, 180, 270))
              """, "shapes"), "matplotlib patches.Arc and patches.Wedge", option="between="),
        _case(Case, "write_ticks_x_as", "mtcars: weights written in tonnes by a Python function", "mtcars",
              _code(FACTS, MT, 'chart.write_ticks_x_as(lambda w: f"{w * 0.4536:.2f} t")', """
                  # no simplydata word reads the tick words yet
                  from matplotlib.backends.backend_agg import FigureCanvasAgg
                  fig = chart._render()
                  FigureCanvasAgg(fig).draw()
                  ax = fig.axes[0]
                  f = chart_facts(ax)
              """, "{" + TICK_HOURS + "}"),
              _library(FLAT, """
                from matplotlib.ticker import FuncFormatter
                ax.xaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"{v * 0.4536:.2f} t"))
                fig.canvas.draw()
              """, extra=TICK_HOURS), "matplotlib FuncFormatter", option="a Python function"),
        _case(Case, "use_colour_scale", "Seatbelts: drivers killed by month and year, colours on an asinh stretch",
              "Seatbelts", _ours(_code('chart = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", '
                                       'value="DriversKilled")', 'chart.use_colour_scale("viridis", stretch="asinh")'),
                                 "colour_norms"),
              _library(SB_GRID, """
                norm = mcolors.AsinhNorm(vmin=float(np.nanmin(wide)), vmax=float(np.nanmax(wide)))
                ax.pcolormesh(wide, cmap="viridis", norm=norm)
              """, "colour_norms"), "matplotlib colors.AsinhNorm", option='stretch="asinh"'),
        _case(Case, "use_colour_scale", "Seatbelts: drivers killed by month and year, colours stretched by x**3",
              "Seatbelts", _ours(_code('chart = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", '
                                       'value="DriversKilled")',
                                       'chart.use_colour_scale("viridis", stretch=sdata.formula("x**3"))'),
                                 "colour_norms"),
              _library(SB_GRID, """
                norm = mcolors.FuncNorm((lambda v: v ** 3, np.cbrt), vmin=float(np.nanmin(wide)),
                                        vmax=float(np.nanmax(wide)))
                ax.pcolormesh(wide, cmap="viridis", norm=norm)
              """, "colour_norms"), "matplotlib colors.FuncNorm", option="stretch=(a formula)"),
        _case(Case, "use_scale_x", "mtcars: fuel use by horsepower, horsepower on a square-root scale from a formula",
              "mtcars", _ours(_code('chart = sdata.chart(data).draw_dots(x="hp", y="mpg")',
                                    'chart.use_scale_x(sdata.formula("x**0.5"))'), "dots", "limits", "tick_places",
                              extra='"function scale": float(ax.get_xscale() == "function")'),
              _library("fig, ax = plt.subplots()", """
                ax.scatter(data["hp"], data["mpg"])
                low, high = ax.get_xlim()
                ax.set_xscale("function", functions=(np.sqrt, np.square))
                ax.set_xlim(low, high)
              """, "dots", "limits", "tick_places", extra='"function scale": float(ax.get_xscale() == "function")'),
              "matplotlib Axes.set_xscale(\"function\")", option="a formula"),
        _case(Case, "sdata.put_side_by_side", "mtcars: fuel use by weight and by horsepower, 20 points apart",
              "mtcars", _ours(_code('a = sdata.chart(data).draw_dots(x="wt", y="mpg")',
                                    'b = sdata.chart(data).draw_dots(x="hp", y="mpg")',
                                    "chart = sdata.put_side_by_side(a, b, gap=20)"), "layout_pads"),
              _library('fig, (ax, right) = plt.subplots(1, 2, layout="constrained")', """
                fig.get_layout_engine().set(w_pad=20 / 72 / 2, h_pad=20 / 72 / 2, wspace=0, hspace=0)
                ax.scatter(data["wt"], data["mpg"])
                right.scatter(data["hp"], data["mpg"])
              """, "layout_pads"), "matplotlib constrained layout pads", option="gap="),
        Case("nums.save", "Seatbelts: drivers killed as a grid of years by months, saved as a picture", "Seatbelts",
             "real data", ours=_code("""
                import os, tempfile
                from matplotlib.image import imread
                import numpy as np
                wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled")
                grid = sdata.number_grid(wide.to_numpy().tolist())
                path = os.path.join(tempfile.mkdtemp(), "drivers.png")
                grid.save(path)
                picture = imread(path)
                {"pixels": float(picture.shape[0] * picture.shape[1]), "colour total": float(picture.sum())}
             """), parent=_code("""
                import os, tempfile
                import numpy as np, matplotlib.pyplot as plt
                from matplotlib.image import imread
                wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled")
                path = os.path.join(tempfile.mkdtemp(), "drivers.png")
                plt.imsave(path, np.ma.masked_invalid(wide.to_numpy(dtype=float)))
                picture = imread(path)
                {"pixels": float(picture.shape[0] * picture.shape[1]), "colour total": float(picture.sum())}
             """), parent_label="matplotlib pyplot.imsave", parent_tolerance=1e-9, option="a .png picture of a grid"),
    ]
