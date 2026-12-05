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


THREE_D = """
    fig = plt.figure()
    ax = fig.add_subplot(projection="3d")
"""
EDGES = '"edge colours": len(f["mark_edges"]), "edge widths": sum(e[2] for e in f["mark_edges"]), ' \
        '"black edges": sum(1 for e in f["mark_edges"] if e[1] == "#000000")'
STYLES = '"bold texts": sum(1 for t in f["text_styles"] if t[1] == "bold"), ' \
         '"italic texts": sum(1 for t in f["text_styles"] if t[2] == "italic"), ' \
         '"letters with a line round": sum(len(t[3]) for t in f["text_styles"])'


def _batch_3(Case):
    return [
        _case(Case, "flip_z", "mtcars: fuel use over weight and horsepower, fuel use upside down", "mtcars",
              _ours('chart = sdata.chart(data).draw_dots_3d(x="wt", y="hp", z="mpg").flip_z()', "z_range"),
              _library(THREE_D, """
                ax.scatter(data["wt"], data["hp"], data["mpg"], depthshade=False)
                ax.invert_zaxis()
              """, "z_range"), "matplotlib Axes3D.invert_zaxis"),
        _case(Case, "draw_one_chart_for_each_group_in", "mtcars: one 3D chart for each number of cylinders, one "
              "fuel-use range for all", "mtcars",
              _code(FACTS, """
                chart = sdata.chart(data).draw_dots_3d(x="wt", y="hp", z="mpg")
                chart.draw_one_chart_for_each_group_in("cyl", same_z=True)
                fig = chart._render()
                ranges = [a.get_zlim() for a in fig.axes if a.name == "3d" and a.get_visible()]
                {"panels": len(ranges), "lowest": float(min(r[0] for r in ranges)), "highest": float(max(r[1] for r in ranges)), "ranges": len(set(ranges))}
              """),
              _code(LIBRARY, """
                fig = plt.figure()
                axes = []
                for k, (name, part) in enumerate(data.groupby("cyl", sort=False)):
                    ax = fig.add_subplot(1, 3, k + 1, projection="3d", **({"sharez": axes[0]} if axes else {}))
                    ax.scatter(part["wt"], part["hp"], part["mpg"])
                    axes.append(ax)
                ranges = [a.get_zlim() for a in axes]
                {"panels": len(ranges), "lowest": float(min(r[0] for r in ranges)), "highest": float(max(r[1] for r in ranges)), "ranges": len(set(ranges))}
              """), "matplotlib add_subplot(projection=\"3d\", sharez=)", option="same_z="),
        _case(Case, "draw_dots", "mtcars: fuel use by weight, each dot with a black line 0.5 points wide", "mtcars",
              _ours('chart = sdata.chart(data).draw_dots(x="wt", y="mpg", edge_colour="black", thickness=0.5)',
                    "dots", extra=EDGES),
              _library("fig, ax = plt.subplots()", """
                ax.scatter(data["wt"], data["mpg"], edgecolors="black", linewidths=0.5)
              """, "dots", extra=EDGES), "matplotlib scatter(edgecolors=, linewidths=)", option="edge_colour="),
        _case(Case, "draw_bars", "warpbreaks: average breaks for each tension, bars with a black line 2 points wide",
              "warpbreaks",
              _ours('chart = sdata.chart(data).draw_bars(x="tension", y="breaks", edge_colour="black", thickness=2)',
                    "bars", extra=EDGES),
              _code(LIBRARY, "import seaborn as sns", NUMBERS_IN, """
                fig, ax = plt.subplots()
                sns.barplot(data, x="tension", y="breaks", errorbar=None, edgecolor="black", linewidth=2, ax=ax)
                f = chart_facts(ax)
              """, _read("bars", extra=EDGES)), "seaborn barplot(edgecolor=, linewidth=)", option="edge_colour="),
        _case(Case, "write_title_on_top", "mtcars: fuel use by weight, the title with a white line round the letters",
              "mtcars", _ours(_code(MT, 'chart.write_title_on_top("Fuel use", edge_colour="white")'),
                              extra=STYLES),
              _library(FLAT, """
                from matplotlib import patheffects
                title = ax.set_title("Fuel use", fontweight="bold")
                title.set_path_effects([patheffects.withStroke(linewidth=3, foreground="white")])
                ax.set_xlabel("wt", fontweight="bold")
                ax.set_ylabel("mpg", fontweight="bold")
              """, extra=STYLES), "matplotlib patheffects.withStroke", option="edge_colour="),
        _case(Case, "write_title_on_top", "mtcars: fuel use by weight, the title in plain sloping letters", "mtcars",
              _ours(_code(MT, 'chart.write_title_on_top("Fuel use", bold=False, italic=True)'), extra=STYLES),
              _library(FLAT, """
                ax.set_title("Fuel use", fontweight="normal", fontstyle="italic")
                ax.set_xlabel("wt", fontweight="bold")
                ax.set_ylabel("mpg", fontweight="bold")
              """, extra=STYLES), "matplotlib set_title(fontweight=, fontstyle=)", option="bold="),
        _case(Case, "draw_arrow", "mtcars: a two-headed arrow from the lightest to the heaviest car", "mtcars",
              _ours(_code(MT, 'chart.draw_arrow(start=[1.513, 30.4], end=[5.424, 10.4], drawn_as="two heads")'),
                    "dots", extra='"two-headed arrows": f["arrow_styles"].count("CurveAB")'),
              _library(FLAT, """
                ax.annotate("", xy=(5.424, 10.4), xytext=(1.513, 30.4), arrowprops=dict(arrowstyle="<->"))
              """, "dots", extra='"two-headed arrows": f["arrow_styles"].count("CurveAB")'),
              "matplotlib annotate(arrowprops=dict(arrowstyle=\"<->\"))", option="drawn_as="),
        _case(Case, "draw_pie", "warpbreaks: breaks for each tension as a pie with a shadow", "warpbreaks",
              _ours('chart = sdata.chart(data).draw_pie(labels="tension", values="breaks", with_shadow=True)',
                    "shapes"),
              _library("fig, ax = plt.subplots()", """
                sizes = data.groupby("tension", sort=False)["breaks"].sum()
                ax.pie(sizes, labels=sizes.index, autopct="%1.0f%%", startangle=90, counterclock=False, shadow=True,
                       wedgeprops=dict(edgecolor="white", linewidth=1.5))
              """, "shapes"), "matplotlib pie(shadow=True)", option="with_shadow="),
        _case(Case, "draw_border_round_page", "mtcars: fuel use by weight, a grey line round the page", "mtcars",
              _ours(_code(MT, 'chart.draw_border_round_page(colour="grey", thickness=1)'),
                    extra='"line width": f["page_edge"][1], "grey": float(f["page_edge"][0].startswith("#808080"))'),
              _library(FLAT, """
                fig.patch.set_edgecolor("grey")
                fig.patch.set_linewidth(1)
              """, extra='"line width": f["page_edge"][1], "grey": float(f["page_edge"][0].startswith("#808080"))'),
              "matplotlib Figure.patch set_edgecolor + set_linewidth"),
        _case(Case, "draw_onto", "mtcars: fuel use by weight drawn on the left panel of a figure of two", "mtcars",
              _code(FACTS, NUMBERS_IN, """
                import matplotlib.pyplot as plt
                figure, (left, right) = plt.subplots(1, 2)
                sdata.chart(data).draw_dots(x="wt", y="mpg").draw_onto(left)
                f = chart_facts(left)
              """, _read("dots", extra='"dots on the right": len(right.collections)')),
              _library("figure, (ax, right) = plt.subplots(1, 2)", """
                ax.scatter(data["wt"], data["mpg"])
              """, "dots", extra='"dots on the right": len(right.collections)'), "matplotlib Axes.scatter on a given Axes"),
        _case(Case, "save", "mtcars: fuel use by weight saved as a .pdf with the dots stored as a picture", "mtcars",
              _code("""
                import os, tempfile
                chart = sdata.chart(data).draw_dots(x="wt", y="mpg")
                path = os.path.join(tempfile.mkdtemp(), "mtcars.pdf")
                chart.save(path, marks_as_picture=True)
                with open(path, "rb") as file:
                    pdf = file.read()
                {"pictures": float(pdf.count(b"/Subtype /Image")), "text kept as text": float(b"/Font" in pdf)}
              """),
              _code(LIBRARY, """
                import os, tempfile
                fig, ax = plt.subplots()
                ax.scatter(data["wt"], data["mpg"]).set_rasterized(True)
                ax.set_xlabel("wt")
                ax.set_ylabel("mpg")
                path = os.path.join(tempfile.mkdtemp(), "mtcars.pdf")
                fig.savefig(path)
                with open(path, "rb") as file:
                    pdf = file.read()
                {"pictures": float(pdf.count(b"/Subtype /Image")), "text kept as text": float(b"/Font" in pdf)}
              """), "matplotlib Artist.set_rasterized(True), Figure.savefig", option="marks_as_picture="),
    ]


def _batch_4(Case):
    read = """
        {"transparency": float(look.get_cell_where('look == "transparency"', column="value")),
         "drawing order": float(look.get_cell_where('look == "drawing order"', column="value")),
         "space x": float(look.get_cell_where('part == "x"', column="value"))}
    """
    return [
        Case("get_look_drawn", "mtcars: fuel use by weight, half see-through dots, the look read back", "mtcars",
             "real data", ours=_code("""
                chart = sdata.chart(data).draw_dots(x="wt", y="mpg", transparency=0.5)
                look = chart.get_look_drawn()
             """, read),
             parent=_code(LIBRARY, """
                fig, ax = plt.subplots()
                dots = ax.scatter(data["wt"], data["mpg"], alpha=0.5)
                {"transparency": 1 - dots.get_alpha(), "drawing order": float(dots.get_zorder()),
                 "space x": float(ax.get_xmargin())}
             """), parent_label="matplotlib Artist.get_alpha, get_zorder, Axes.get_xmargin", parent_tolerance=1e-9),
    ]


def _batch_5(Case):
    return [
        _case(Case, "draw_oval", "mtcars: an oval round the middle of the cars, as wide as their weights spread",
              "mtcars", _ours(_code(MT, "chart.draw_oval(centre=[3.21725, 20.090625], width=1.956, height=12.05, "
                                         "angle=-15)"), "shapes", extra='"centre x": float(ax.patches[0].center[0]), "centre y": float(ax.patches[0].center[1]), "width": float(ax.patches[0].width), "height": float(ax.patches[0].height), "angle": float(ax.patches[0].angle)'),
              _library(FLAT, """
                from matplotlib.patches import Ellipse
                ax.add_patch(Ellipse((3.21725, 20.090625), 1.956, 12.05, angle=-15))
              """, "shapes", extra='"centre x": float(ax.patches[0].center[0]), "centre y": float(ax.patches[0].center[1]), "width": float(ax.patches[0].width), "height": float(ax.patches[0].height), "angle": float(ax.patches[0].angle)'), "matplotlib patches.Ellipse"),
        _case(Case, "draw_polygon", "mtcars: a triangle through the lightest, the heaviest and the most frugal car, "
              "and a hexagon round the average car", "mtcars",
              _ours(_code(MT, "chart.draw_polygon(corners=[[1.513, 30.4], [5.424, 10.4], [1.835, 33.9]])",
                          "chart.draw_polygon(sides=6, centre=[3.21725, 20.090625], radius=1)"), "shapes", extra='"hexagon corners": numbers_in([p.get_patch_transform().transform(p.get_path().vertices).tolist() for p in ax.patches])[1]'),
              _library(FLAT, """
                from matplotlib.patches import Polygon, RegularPolygon
                ax.add_patch(Polygon([[1.513, 30.4], [5.424, 10.4], [1.835, 33.9]], closed=True))
                ax.add_patch(RegularPolygon((3.21725, 20.090625), numVertices=6, radius=1))
              """, "shapes", extra='"hexagon corners": numbers_in([p.get_patch_transform().transform(p.get_path().vertices).tolist() for p in ax.patches])[1]'), "matplotlib patches.Polygon and patches.RegularPolygon"),
    ]


def cases(Case):
    return _batch_3(Case) + _batch_4(Case) + _batch_5(Case) + [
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
