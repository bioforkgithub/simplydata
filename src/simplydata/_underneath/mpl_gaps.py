"""matplotlib gaps (2026-12-05; design proposals.md, decisions J1-J16 under the owner's standing approval): the
options existing chart words take with a sibling's name and meaning, and the new words of the gaps batches, each
next to the same job in matplotlib. As in charts.py, the chart's data are compared, not its pixels: the shapes drawn,
the ticks, the origin of a round chart, the colour norm (its kind, its ends and the share it gives the middle of the
range), the colours of the words, the layout's pads. Where the job is a file, the file's contents are compared."""

from . import Entry
from .charts import LOOK

_MARKS = '''
            import matplotlib.pyplot as plt
            import pandas as pd
            df = pd.read_csv("marks.csv")
            fig, ax = plt.subplots()
            ax.scatter(df["hours"], df["marks"], color="#0072B2")
'''
_WEATHER_POLAR = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            ax = plt.figure().add_subplot(projection="polar")
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            ax.scatter(np.deg2rad(df["wind_direction"]), df["wind_speed"], color="#0072B2", zorder=3)
'''
_ISLAND = '''
            import pandas as pd, matplotlib.pyplot as plt, matplotlib.colors as mcolors
            df = pd.read_csv("island.csv")
            wide = df.pivot(index="north", columns="east", values="height")
            fig, ax = plt.subplots()
'''


def _marks(*steps):
    return '''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks")
''' + "".join(f"            chart.{s}\n" for s in steps)


def _polar(first, *steps):
    return f'''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.{first}
''' + "".join(f"            chart.{s}\n" for s in steps)


def _island(step):
    return f'''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height")
            chart.{step}
'''


ENTRIES = [
    Entry(
        word="start_again", data="marks",
        ours=_marks('write_title_on_top("Marks")', "start_again()", 'draw_dots(x="hours", y="height")'),
        code={"matplotlib": _MARKS + '''
            ax.set_title("Marks")
            # start_again(): the steps taken off, the table kept
            ax.cla()
            ax.scatter(df["hours"], df["height"], color="#0072B2")
        '''},
        compare="chart", check=("dots",),
        also="simplydata also writes the axis names from the columns; chart.undo() brings the steps back. " + LOOK,
    ),
    Entry(
        word="write_note", option="colour=", data="marks",
        ours=_marks('write_note("Peak", x=3, y=90, colour="teal")'),
        code={"matplotlib": _MARKS + '''
            # write_note("Peak", x=3, y=90, colour="teal")
            ax.annotate("Peak", xy=(3, 90), xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", color="teal")
        '''},
        compare="chart", check=("text_colours",),
        also="simplydata also puts a soft box behind the note so it stays readable over lines. " + LOOK,
    ),
    Entry(
        word="draw_polar", option="hole=", data="weather",
        ours=_polar('draw_polar(angle="wind_direction", distance="wind_speed", hole=0.3)', "set_range_y(0, 10)"),
        code={"matplotlib": _WEATHER_POLAR + '''
            # draw_polar(..., hole=0.3), then set_range_y(0, 10): 0.3 of the radius left empty
            ax.set_ylim(0, 10)
            ax.set_rorigin(0 - 0.3 / (1 - 0.3) * (10 - 0))
        '''},
        compare="chart", check=("polar_origin", "dots", "polar_start"),
        also="simplydata also names the axes from the columns. " + LOOK,
    ),
    Entry(
        word="draw_circle", option="hole=", data="marks",
        ours=_marks("draw_circle(centre=[5, 70], radius=1, hole=0.5)"),
        code={"matplotlib": _MARKS + '''
            from matplotlib.patches import Annulus
            # draw_circle(centre=[5, 70], radius=1, hole=0.5): a ring
            ax.add_patch(Annulus((5, 70), 1, 0.5))
        '''},
        compare="chart", check=("shapes",),
        also="simplydata also colours the ring in the chart's first colour, a little see-through. " + LOOK,
    ),
    Entry(
        word="draw_circle", option="between=", data="marks",
        ours=_marks("draw_circle(centre=[5, 70], radius=1, between=[0, 90], hollow=True)",
                    "draw_circle(centre=[2, 50], radius=1, between=[90, 180])"),
        code={"matplotlib": _MARKS + '''
            from matplotlib.patches import Arc, Wedge
            # draw_circle(..., between=[0, 90], hollow=True): an arc; filled: a slice
            ax.add_patch(Arc((5, 70), 2, 2, theta1=0, theta2=90))
            ax.add_patch(Wedge((2, 50), 1, 90, 180))
        '''},
        compare="chart", check=("shapes",),
        also="simplydata also colours them in the chart's first colour. " + LOOK,
    ),
    Entry(
        word="put_ticks_x", option="on a round chart", data="weather",
        ours=_polar('draw_polar(angle="wind_direction", distance="wind_speed")',
                    'put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"])', "set_range_x(0, 270)"),
        code={"matplotlib": _WEATHER_POLAR + '''
            # put_ticks_x(0, 90, 180, 270, labels=[...]) and set_range_x(0, 270): degrees
            ax.set_thetagrids([0, 90, 180, 270], labels=["N", "E", "S", "W"])
            ax.set_thetalim(0, np.deg2rad(270))
        '''},
        compare="chart", check=("tick_places", "limits", "polar_start"),
        also="the angles are in the chart's own turn (degrees, or full_turn=). " + LOOK,
    ),
    Entry(
        word="write_ticks_x_as", option="a Python function", data="marks",
        ours=_marks('write_ticks_x_as(lambda hours: f"{hours:g} h")'),
        code={"matplotlib": _MARKS + '''
            from matplotlib.ticker import FuncFormatter
            # write_ticks_x_as(lambda hours: f"{hours:g} h")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"{v:g} h"))
        '''},
        compare="chart", check=("ticks",),
        also="a function that fails, or gives no text, stops at the word's tick with its value. " + LOOK,
    ),
    Entry(
        word="use_colour_scale", option='stretch="asinh"', data="island",
        ours=_island('use_colour_scale("viridis", stretch="asinh")'),
        code={"matplotlib": _ISLAND + '''
            # draw_heatmap(...), then use_colour_scale("viridis", stretch="asinh")
            norm = mcolors.AsinhNorm(vmin=df["height"].min(), vmax=df["height"].max())
            ax.pcolormesh(wide.columns, wide.index, wide, cmap="viridis", norm=norm)
        '''},
        compare="chart", check=("colour_norms",),
        also="simplydata also adds the colour bar and names the axes. " + LOOK,
    ),
    Entry(
        word="use_colour_scale", option="stretch=(a formula)", data="island",
        ours=_island('use_colour_scale("viridis", stretch=sdata.formula("x**3"))'),
        code={"matplotlib": _ISLAND + '''
            import numpy as np
            # use_colour_scale("viridis", stretch=the formula x**3): the way back from SymPy
            norm = mcolors.FuncNorm((lambda v: v ** 3, np.cbrt), vmin=df["height"].min(), vmax=df["height"].max())
            ax.pcolormesh(wide.columns, wide.index, wide, cmap="viridis", norm=norm)
        '''},
        compare="chart", check=("colour_norms",),
        also="simplydata finds the way back with SymPy solve and stops when the formula does not go one way only. "
             + LOOK,
    ),
    Entry(
        word="use_scale_x", option="a formula", data="marks",
        ours=_marks('use_scale_x(sdata.formula("x**0.5"))'),
        code={"matplotlib": _MARKS + '''
            import numpy as np
            # use_scale_x(the formula x**0.5): the way back from SymPy
            low, high = ax.get_xlim()
            ax.set_xscale("function", functions=(np.sqrt, np.square))
            ax.set_xlim(low, high)
        '''},
        compare="chart", check=("scales", "limits", "tick_places"),
        also="simplydata finds the way back with SymPy solve and stops when the formula does not go one way only. "
             + LOOK,
    ),
    Entry(
        word="put_ticks_x", option='every="10 seconds"', data="sensor",
        ours='''
            table = sdata.table(sdata.get_example("sensor"))
            table.add_column("clock", "time")
            chart = sdata.chart(table)
            chart.draw_lines(x="clock", y="signal")
            chart.put_ticks_x(every="10 seconds")
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, matplotlib.dates as mdates, pandas as pd
            df = pd.read_csv("sensor.csv")
            fig, ax = plt.subplots()
            ax.plot(df["time"], df["signal"])
            # put_ticks_x(every="10 seconds")
            ax.xaxis.set_major_locator(mdates.SecondLocator(interval=10))
        '''},
        compare="none",
        note="checked in tests/test_mpl_gaps.py on times one second apart: the ticks come from matplotlib's "
             "SecondLocator(interval=10) (MicrosecondLocator for milliseconds and microseconds); the practice tables "
             "hold no clock times to the second, so nothing is compared here.",
    ),
    Entry(
        word="sdata.put_side_by_side", option="gap=", data="marks",
        ours='''
            marks = sdata.get_example("marks")
            a = sdata.chart(marks).draw_dots(x="hours", y="marks")
            b = sdata.chart(marks).draw_dots(x="height", y="marks")
            sdata.put_side_by_side(a, b, gap=20)
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, pandas as pd
            df = pd.read_csv("marks.csv")
            fig, (ax, right) = plt.subplots(1, 2, layout="constrained")
            # put_side_by_side(a, b, gap=20): 20 points between them
            fig.get_layout_engine().set(w_pad=20 / 72 / 2, h_pad=20 / 72 / 2, wspace=0, hspace=0)
            ax.scatter(df["hours"], df["marks"])
            right.scatter(df["height"], df["marks"])
        '''},
        compare="chart", check=("layout_pads",),
        also="simplydata draws each chart in a cell of its own (a sub-figure). " + LOOK,
    ),
    Entry(
        word="nums.save", option="a .png picture of a grid",
        ours='''
            import tempfile, os
            from matplotlib.image import imread
            grid = sdata.number_grid([[1, 2, 3], [4, 5, 6]])
            path = os.path.join(tempfile.mkdtemp(), "heights.png")
            grid.save(path)
            imread(path)
        ''',
        code={"matplotlib": '''
            import tempfile, os
            import numpy as np, matplotlib.pyplot as plt
            from matplotlib.image import imread
            path = os.path.join(tempfile.mkdtemp(), "heights.png")
            # grid.save("heights.png"): one pixel for each cell
            plt.imsave(path, np.array([[1, 2, 3], [4, 5, 6]], dtype=float))
            imread(path)
        '''},
        compare="value",
    ),
    Entry(
        word="save", option=".mp4", data="growth",
        ours='''
            import tempfile
            chart = sdata.chart(sdata.get_example("growth"))
            chart.draw_lines(x="year", y="population", colour="country")
            chart.animate(over="year")
            chart.save(tempfile.gettempdir() + "/growth.mp4")
        ''',
        compare="none",
        note="the frames are drawn as for a .gif and written by matplotlib's animation.FFMpegWriter(fps=1 / "
             "seconds_per_frame), which needs the ffmpeg program; tests/test_mpl_gaps.py checks the file is an MP4 "
             "video, and that without ffmpeg the save stops with how to get it.",
    ),
    # ------------------------------------------------------------------ batch 3: small new names
    Entry(
        word="flip_z", data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.flip_z()
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, pandas as pd
            df = pd.read_csv("marks.csv")
            ax = plt.figure().add_subplot(projection="3d")
            ax.scatter(df["hours"], df["height"], df["marks"], color="#0072B2", depthshade=False)
            # flip_z(): the height upside down
            ax.invert_zaxis()
        '''},
        compare="chart", check=("z_range",),
        also="simplydata also names the three axes from the columns. " + LOOK,
    ),
    Entry(
        word="draw_one_chart_for_each_group_in", option="same_z=", data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.draw_one_chart_for_each_group_in("class", same_z=True)
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, pandas as pd
            df = pd.read_csv("marks.csv")
            fig = plt.figure()
            # draw_one_chart_for_each_group_in("class", same_z=True): one height for all
            ax = fig.add_subplot(1, 3, 1, projection="3d")
            for k, (name, part) in enumerate(df.groupby("class", sort=False)):
                panel = ax if k == 0 else fig.add_subplot(1, 3, k + 1, projection="3d", sharez=ax)
                panel.scatter(part["hours"], part["height"], part["marks"])
        '''},
        compare="chart", check=("z_range",),
        also="simplydata also shares x and y (same_x=, same_y=) and names each small chart by its group. " + LOOK,
    ),
    Entry(
        word="draw_dots", option="edge_colour=", data="marks",
        ours=_marks().replace('draw_dots(x="hours", y="marks")',
                              'draw_dots(x="hours", y="marks", edge_colour="black", thickness=0.5)'),
        code={"matplotlib": '''
            import matplotlib.pyplot as plt
            import pandas as pd
            df = pd.read_csv("marks.csv")
            fig, ax = plt.subplots()
            # draw_dots(x="hours", y="marks", edge_colour="black", thickness=0.5)
            ax.scatter(df["hours"], df["marks"], edgecolors="black", linewidths=0.5)
        '''},
        compare="chart", check=("mark_edges", "dots"),
        also="thickness= is the width of that line in points. " + LOOK,
    ),
    Entry(
        word="draw_bars", option="edge_colour=", data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_bars(x="class", y="marks", edge_colour="black", thickness=2)
        ''',
        code={"seaborn": '''
            import matplotlib.pyplot as plt, seaborn as sns
            import pandas as pd
            df = pd.read_csv("marks.csv")
            fig, ax = plt.subplots()
            # draw_bars(x="class", y="marks", edge_colour="black", thickness=2)
            sns.barplot(df, x="class", y="marks", errorbar=None, edgecolor="black", linewidth=2, ax=ax)
        '''},
        compare="chart", check=("mark_edges", "bars"),
        also="the bars are the averages, as draw_bars always draws them; thickness= is the width of the line. "
             + LOOK,
    ),
    Entry(
        word="write_title_on_top", option="edge_colour=", data="marks",
        ours=_marks('write_title_on_top("Marks", edge_colour="white")'),
        code={"matplotlib": _MARKS + '''
            from matplotlib import patheffects
            # write_title_on_top("Marks", edge_colour="white"): a line round the letters
            title = ax.set_title("Marks", fontweight="bold")
            title.set_path_effects([patheffects.withStroke(linewidth=3, foreground="white")])
            ax.set_xlabel("hours", fontweight="bold")
            ax.set_ylabel("marks", fontweight="bold")
        '''},
        compare="chart", check=("text_styles",),
        also="the same option on label_x, label_y, write_note and the other words that write text. " + LOOK,
    ),
    Entry(
        word="write_title_on_top", option="bold=", data="marks",
        ours=_marks('write_title_on_top("Marks", bold=False, italic=True)'),
        code={"matplotlib": _MARKS + '''
            # write_title_on_top("Marks", bold=False, italic=True)
            ax.set_title("Marks", fontweight="normal", fontstyle="italic")
            ax.set_xlabel("hours", fontweight="bold")
            ax.set_ylabel("marks", fontweight="bold")
        '''},
        compare="chart", check=("text_styles",),
        also="italic= goes with it; both are on label_x, label_y, write_note, write_small_title_under_title and "
             "write_caption_at_bottom too. " + LOOK,
    ),
    Entry(
        word="draw_arrow", option="drawn_as=", data="marks",
        ours=_marks('draw_arrow(start=[2, 40], end=[4, 60], drawn_as="two heads")'),
        code={"matplotlib": _MARKS + '''
            # draw_arrow(start=[2, 40], end=[4, 60], drawn_as="two heads")
            ax.annotate("", xy=(4, 60), xytext=(2, 40), arrowprops=dict(arrowstyle="<->"))
        '''},
        compare="chart", check=("arrow_styles",),
        also='"filled head" is arrowstyle "-|>", "fat" is "simple". ' + LOOK,
    ),
    Entry(
        word="draw_pie", option="with_shadow=", data="growth",
        ours='''
            chart = sdata.chart(sdata.get_example("growth"))
            chart.draw_pie(labels="country", values="population", with_shadow=True)
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, pandas as pd
            df = pd.read_csv("growth.csv")
            sizes = df.groupby("country", sort=False)["population"].sum()
            fig, ax = plt.subplots()
            # draw_pie(labels="country", values="population", with_shadow=True)
            ax.pie(sizes, labels=sizes.index, autopct="%1.0f%%", startangle=90, counterclock=False, shadow=True,
                   wedgeprops=dict(edgecolor="white", linewidth=1.5))
        '''},
        compare="chart", check=("shapes",),
        also="simplydata also colours the slices in its own colours. " + LOOK,
    ),
    Entry(
        word="draw_border_round_page", data="marks",
        ours=_marks('draw_border_round_page(colour="grey", thickness=1)'),
        code={"matplotlib": _MARKS + '''
            # draw_border_round_page(colour="grey", thickness=1)
            fig.patch.set_edgecolor("grey")
            fig.patch.set_linewidth(1)
        '''},
        compare="chart", check=("page_edge",),
        also="savefig draws the line, also on a page trimmed to what is drawn and with see_through=True. " + LOOK,
    ),
    Entry(
        word="draw_onto", data="marks",
        ours='''
            import matplotlib.pyplot as plt
            figure, (left, right) = plt.subplots(1, 2)
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks")
            chart.draw_onto(left)
        ''',
        code={"matplotlib": '''
            import matplotlib.pyplot as plt, pandas as pd
            df = pd.read_csv("marks.csv")
            figure, (ax, right) = plt.subplots(1, 2)
            # draw_onto(left): the chart's steps on that Axes
            ax.scatter(df["hours"], df["marks"], color="#0072B2")
        '''},
        compare="chart", check=("dots",),
        also="the figure is yours: its size, layout and saving are matplotlib's. " + LOOK,
    ),
    Entry(
        word="save", option="marks_as_picture=", data="marks",
        ours='''
            import tempfile
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks")
            chart.save(tempfile.gettempdir() + "/marks.pdf", marks_as_picture=True)
        ''',
        compare="none",
        note="the dots, lines, bars and shapes are set to be stored as a picture (matplotlib "
             "Artist.set_rasterized(True)) before savefig writes the .pdf, .svg or .eps file; tests/test_mpl_gaps.py "
             "checks the file holds an image and still holds the text as text.",
    ),
    # ------------------------------------------------------------------ batch 4: the look read back
    Entry(
        word="get_look_drawn", data="marks",
        ours=_marks('use_background_colour("ivory")') + '''
            look = chart.get_look_drawn()
            look.keep_rows_where("part", is_equal_to="chart")
''',
        code={"matplotlib": _MARKS + '''
            from matplotlib.colors import to_hex
            ax.set_facecolor("ivory")
            # get_look_drawn(): each look from matplotlib's own getter
            looks = {"background colour": to_hex(ax.get_facecolor()), "frame": ax.get_frame_on(),
                     "grid under marks": ax.get_axisbelow() is True, "shape": ax.get_aspect()}
            pd.DataFrame({"panel": pd.array([0] * 4, dtype="Int64"), "part": "chart",
                          "look": list(looks), "value": list(looks.values())})
        '''},
        compare="table",
        also="simplydata also reads the page, the axes' space around the data and each layer's look. " + LOOK,
    ),
    # ------------------------------------------------------------------ batch 5: shapes
    Entry(
        word="draw_oval", data="marks",
        ours=_marks("draw_oval(centre=[5, 70], width=2, height=10, angle=30)"),
        code={"matplotlib": _MARKS + '''
            from matplotlib.patches import Ellipse
            # draw_oval(centre=[5, 70], width=2, height=10, angle=30)
            ax.add_patch(Ellipse((5, 70), 2, 10, angle=30))
        '''},
        compare="chart", check=("shapes",),
        also="simplydata also colours it in the chart's first colour, a little see-through. " + LOOK,
    ),
    Entry(
        word="draw_polygon", data="marks",
        ours=_marks("draw_polygon(corners=[[1, 40], [3, 80], [5, 50]])", "draw_polygon(sides=6, centre=[5, 70], radius=1)"),
        code={"matplotlib": _MARKS + '''
            from matplotlib.patches import Polygon, RegularPolygon
            # draw_polygon(corners=[...]) and draw_polygon(sides=6, centre=[5, 70], radius=1)
            ax.add_patch(Polygon([[1, 40], [3, 80], [5, 50]], closed=True))
            ax.add_patch(RegularPolygon((5, 70), numVertices=6, radius=1))
        '''},
        compare="chart", check=("shapes",),
        also="simplydata also colours them in the chart's first colour, a little see-through. " + LOOK,
    ),
]
