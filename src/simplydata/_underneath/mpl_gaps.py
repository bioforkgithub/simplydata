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
]
