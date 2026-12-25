"""matplotlib gallery, batches 1 and 2 (names approved by Manish on 2026-11-29): the colour scale and the colour bar,
contours, relief (hill shading), lines and bands, the hat graph, error bars and spectra, drawn with matplotlib,
seaborn, NumPy and SciPy. As in charts.py, the chart's data are compared, not its pixels. Where what an option changes
is only seen in the colours, the entry reads the colour of every cell back with chart.get_numbers_drawn() and compares
it with the colours matplotlib gives the same cells; where it is only seen in pixels (a smoothing, a hatch pattern,
ticks along a line, light on a 3D surface), the entry says so and compares nothing (compare="none")."""

from . import Entry
from .charts import LOOK, LOOK_BUT_COLOURS

_ISLAND = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("island.csv")
            fig, ax = plt.subplots()
            wide = df.pivot(index="north", columns="east", values="height")
'''
_ISLAND_SNS = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("island.csv")
            wide = df.pivot_table(index="north", columns="east", values="height", sort=False)
            fig, ax = plt.subplots()
'''
_COLOURS = '''
            mesh = ax.collections[0]
            values = np.ma.filled(mesh.get_array(), np.nan).ravel()
            pd.DataFrame({"value": values, "colour": [to_hex(c, keep_alpha=c[3] < 1) for c in mesh.to_rgba(values)]})
'''
_READ_COLOURS = '''
            drawn = chart.get_numbers_drawn()
            drawn.keep_columns("value", "colour")
'''
_COLOUR_NOTE = ("chart.get_numbers_drawn() reads back the number and the colour of every cell, so the colours "
                "matplotlib gave the cells are compared, not only the numbers. ")


def _island_heatmap(step, options=""):
    return f'''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height"{options})
            chart.{step}
''' + _READ_COLOURS


def _scale_entry(option, step, library, imports="", choices=(), also=""):
    """An option of use_colour_scale, checked on the colour of every cell of the island's heat map."""
    head = "            from matplotlib.colors import to_hex" + (", " + imports if imports else "")
    return Entry(word="use_colour_scale", option=option, data="island", ours=_island_heatmap(step),
                 code={"seaborn": "\n" + head + _ISLAND_SNS + library + _COLOURS},
                 compare="table", choices=choices, also=_COLOUR_NOTE + also + LOOK)


_WEATHER_TABLE = '''
            table = sdata.get_example("weather")
            table.add_column("spread", "rain / 20")
'''
_WEATHER_CHART = '''
            chart = table.start_chart()
            chart.draw_dots(x="month_number", y="temperature")
'''
_WEATHER_ERRORS = '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            df["spread"] = df["rain"] / 20
            fig, ax = plt.subplots()
            sns.scatterplot(df, x="month_number", y="temperature", ax=ax)
            bars = dict(fmt="none", capsize=4, elinewidth=1.5, capthick=1.5, zorder=3)
'''


def _error_entry(option, call, library, check=("segments",), choices=(), also="", before=""):
    return Entry(word="draw_error_bars", option=option, data="weather",
                 ours=_WEATHER_TABLE + before + _WEATHER_CHART + f"            chart.{call}\n",
                 code={"matplotlib": _WEATHER_ERRORS + f"            # {call}\n" + library},
                 compare="chart", check=check, choices=choices, also=also + LOOK)


_PAGE = '''
            weather = sdata.get_example("weather")
            rain = sdata.chart(weather).draw_heatmap(x="month", y="city", value="rain")
            wind = sdata.chart(weather).draw_heatmap(x="month", y="city", value="wind_speed")
            sdata.{word}(rain, wind, with_one_colour_bar=True)
'''
_PAGE_LIBRARY = '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            # {word}(rain, wind, with_one_colour_bar=True)
            cells = [df.pivot_table(index="city", columns="month", values=v, aggfunc="mean", sort=False)
                     for v in ("rain", "wind_speed")]
            low, high = min(c.min().min() for c in cells), max(c.max().max() for c in cells)  # (1)
            fig = plt.figure(layout="constrained")
            for part, wide in zip(fig.subfigures({rows}, {columns}).flat, cells):
                sns.heatmap(wide, cmap="viridis", vmin=low, vmax=high, cbar=False, ax=part.add_subplot())
            fig.colorbar(fig.axes[0].collections[0], ax=fig.axes[-1], label="rain")     # (2)
            fig
'''
_PAGE_CHOICES = ("every chart gets the same ends on its colour scale, the lowest and the highest number of all of "
                 "them, so one colour is one number on every chart.",
                 "their own colour bars go and one bar is drawn for all, named as the first chart's bar; \"each row\" "
                 "gives each row its own bar, \"each column\" each column (under it).")


def _page_entry(word, rows, columns):
    return Entry(word=f"sdata.{word}", option="with_one_colour_bar=", data="weather",
                 ours=_PAGE.replace("{word}", word),
                 code={"seaborn": _PAGE_LIBRARY.replace("{word}", word).replace("{rows}", str(rows))
                       .replace("{columns}", str(columns))},
                 compare="chart", check=("cells",), choices=_PAGE_CHOICES,
                 also="The cells of the first chart are compared: their numbers, colour map and the two ends of the "
                      "shared scale. The bar sits in a narrow column of its own on the right of the page. " + LOOK)


_SENSOR = '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            from scipy import signal
            df = pd.read_csv("sensor.csv").sort_values("time")
            a, b = df["signal"].to_numpy(), df["vibration"].to_numpy()
'''

ENTRIES = [
    # ------------------------------------------------------------------ the colour bar
    Entry(
        word="put_colour_bar_inside",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height")
            chart.put_colour_bar_inside("bottom right")
        ''',
        code={"matplotlib": _ISLAND + '''
            gx, gy = np.meshgrid(wide.columns, wide.index)
            bands = ax.contourf(gx, gy, wide.to_numpy(dtype=float), levels=10, cmap="viridis")
            ax.contour(bands, colors="white", linewidths=0.5, alpha=0.6, linestyles="solid")
            # put_colour_bar_inside("bottom right")
            inside = ax.inset_axes([0.90, 0.05, 0.035, 0.40])                   # (1)
            fig.colorbar(bands, cax=inside, label="height")
            inside.yaxis.set_ticks_position("left")                             # (2)
            inside.yaxis.set_label_position("left")
        '''},
        compare="chart",
        check=("shapes", "insets"),
        choices=("a slim bar, 0.035 of the chart wide and 0.4 of it high, near the corner (matplotlib inset_axes); "
                 "\"top\" and \"bottom\" lay it down.",
                 "on the right side its numbers and name face inwards, into the chart, so they stay inside it.",),
        also="The map gets the room the bar took beside it. " + LOOK,
    ),
    Entry(
        word="show_counts_on_colour_bar",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height")
            chart.use_colour_scale("viridis", steps=[-10, 0, 25, 50, 100, 150])
            chart.show_counts_on_colour_bar()
        ''',
        compare="none",
        note="simplydata's own drawing on the colour bar: the numbers behind the colours are counted between the steps "
             "of the scale (NumPy histogram(np.clip(values, edges[0], edges[-1]), bins=edges); 20 equal steps on a "
             "smooth scale) and drawn as bars along the bar (Axes.barh on the colour bar's axes), each in its own "
             "colour, cmap(norm(middle of the step)). Nothing in chart_facts reads inside a colour bar, so nothing "
             "is compared here; tests/test_mpl_gallery_batches_1_2.py checks the counts against NumPy.",
    ),
    # ------------------------------------------------------------------ shading and names
    Entry(
        word="shade_where",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature")
            chart.shade_where("rain > 100")
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            sns.lineplot(df, x="month_number", y="temperature", errorbar=None, ax=ax)
            # shade_where("rain > 100")
            holds = (df["rain"] > 100).groupby(df["month_number"]).any()           # (1)
            x, on = holds.index.to_numpy(dtype=float), holds.to_numpy()
            middles = (x[:-1] + x[1:]) / 2
            left, right = np.r_[x[:1], middles], np.r_[middles, x[-1:]]              # (2)
            starts, ends = on & ~np.r_[False, on[:-1]], on & ~np.r_[on[1:], False]
            edges = np.column_stack([left[starts], right[ends], right[ends]]).ravel()
            tops = np.tile([1.0, 1.0, np.nan], starts.sum())                         # (3)
            ax.fill_between(edges, 0, tops, color="grey", alpha=0.2, transform=ax.get_xaxis_transform())
        '''},
        compare="chart",
        check=("lines", "shapes"),
        choices=("the condition is checked on each row; an x where several rows meet is shaded when any of them holds "
                 "(here a month where any city had more than 100 of rain).",
                 "each x where it holds is shaded halfway to its neighbours (to the x itself at the ends of the "
                 "axis), so a single month shows too; neighbouring months join into one stretch.",
                 "from the bottom to the top of the chart, whatever the y range (the x axis's own transform); an "
                 "empty value after each stretch ends it there.",),
        also="The condition is written as in table.keep_rows_where. The band is drawn behind the lines (zorder=0) "
             "with no edge line. " + LOOK,
    ),
    Entry(
        word="write_names_at_end_of_lines",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature", colour="city")
            chart.write_names_at_end_of_lines()
        ''',
        code={"seaborn": '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            sns.lineplot(df, x="month_number", y="temperature", hue="city", errorbar=None, ax=ax)
            # write_names_at_end_of_lines()
            ax.get_legend().remove()
            colours = ["#0072B2", "#E69F00", "#009E73"]
            for (city, rows), colour in zip(df.groupby("city", sort=False), colours):
                last = rows.groupby("month_number")["temperature"].mean()
                ax.annotate(city, (last.index[-1], last.iloc[-1]), xytext=(6, 0),   # (1)
                            textcoords="offset points", ha="left", va="center", color=colour)
        '''},
        compare="chart",
        check=("lines", "texts", "text_places", "legend"),
        choices=("each name 6 points right of the last point of its line, in the line's colour; names closer than "
                 "one line of text are moved apart up and down (here none are). The legend goes, since the names "
                 "say the same.",),
        also="colour=\"black\" writes every name in that colour. " + LOOK,
    ),
    # ------------------------------------------------------------------ use_colour_scale: the new options
    _scale_entry("colour_below=", 'use_colour_scale("viridis", between=[0, 100], colour_below="white")', '''
            # use_colour_scale("viridis", between=[0, 100], colour_below="white")
            below = plt.get_cmap("viridis").with_extremes(under="white")           # (1)
            sns.heatmap(wide, cmap=below, vmin=0, vmax=100, cbar=False, ax=ax)
            fig.colorbar(ax.collections[0], ax=ax, extend="min", label="height")
''', choices=("numbers below the low end get white instead of the end colour, and the colour bar ends in a white "
              "arrow at the bottom (extend=\"min\").",)),
    _scale_entry("colour_above=", 'use_colour_scale("viridis", between=[0, 100], colour_above="black")', '''
            # use_colour_scale("viridis", between=[0, 100], colour_above="black")
            above = plt.get_cmap("viridis").with_extremes(over="black")            # (1)
            sns.heatmap(wide, cmap=above, vmin=0, vmax=100, cbar=False, ax=ax)
            fig.colorbar(ax.collections[0], ax=ax, extend="max", label="height")
''', choices=("numbers above the high end get black, and the colour bar ends in a black arrow at the top "
              "(extend=\"max\").",)),
    Entry(
        word="use_colour_scale",
        option="colour_for_empty_cells=",
        data="made-up",
        ours='''
            chart = sdata.chart({"x": [1, 2, 1, 2], "y": [1, 1, 2, 2], "value": [3.0, None, 5.0, 2.0]})
            chart.draw_heatmap(x="x", y="y", value="value")
            chart.use_colour_scale("viridis", colour_for_empty_cells="grey")
''' + _READ_COLOURS,
        code={"seaborn": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            from matplotlib.colors import to_hex
            wide = pd.DataFrame([[3.0, np.nan], [5.0, 2.0]], index=[1, 2], columns=[1, 2])
            fig, ax = plt.subplots()
            # use_colour_scale("viridis", colour_for_empty_cells="grey")
            empty = plt.get_cmap("viridis").with_extremes(bad="grey")              # (1)
            sns.heatmap(wide, cmap=empty, vmin=2, vmax=5, cbar=False, ax=ax)
''' + _COLOURS},
        compare="table",
        choices=("an empty cell is drawn in grey (the map's \"bad\" colour) instead of being left out, so it shows as "
                 "missing rather than as the background.",),
        also=_COLOUR_NOTE + LOOK,
    ),
    _scale_entry("stretch=", 'use_colour_scale("magma", stretch="square root")', '''
            # use_colour_scale("magma", stretch="square root")
            low, high = np.nanmin(wide), np.nanmax(wide)
            stretched = PowerNorm(gamma=0.5, vmin=low, vmax=high)                    # (1)
            sns.heatmap(wide, cmap="magma", norm=stretched, cbar=False, ax=ax)
''', imports="PowerNorm", choices=("\"square root\" is the power 0.5 (matplotlib PowerNorm(gamma=0.5)): more colours "
                                   "for the small numbers; a number is that power.",)),
    _scale_entry("log_scale=", 'use_colour_scale(log_scale="both signs")', '''
            # use_colour_scale(log_scale="both signs")
            half = np.nanmax(np.abs(wide))                                           # (1)
            start = 10.0 ** np.floor(np.log10(np.nanmin(np.abs(wide)[wide != 0])))   # (2)
            both = SymLogNorm(linthresh=start, linscale=1.0, vmin=-half, vmax=half, base=10)
            sns.heatmap(wide, cmap="RdBu_r", norm=both, cbar=False, ax=ax)
''', imports="SymLogNorm", choices=(
        "a log scale on both sides of 0 (matplotlib SymLogNorm, base 10) on the two-sided map \"blue to red\", "
        "going equally far below and above 0, so 0 gets the white middle.",
        "the scale is straight between -log_from and log_from; without log_from= it starts at the smallest size above "
        "0, rounded down to a power of 10 (never more than 6 powers of 10 below the biggest).")),
    _scale_entry("log_from=", 'use_colour_scale(log_scale="both signs", log_from=10)', '''
            # use_colour_scale(log_scale="both signs", log_from=10)
            half = np.nanmax(np.abs(wide))
            both = SymLogNorm(linthresh=10, linscale=1.0, vmin=-half, vmax=half, base=10)  # (1)
            sns.heatmap(wide, cmap="RdBu_r", norm=both, cbar=False, ax=ax)
''', imports="SymLogNorm", choices=("log_from= is matplotlib's linthresh: the scale is straight from -10 to 10 and a "
                                    "log scale beyond, on both sides.",)),
    # ------------------------------------------------------------------ draw_heatmap: the new options
    Entry(
        word="draw_heatmap",
        option="smoothed=",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height", smoothed=True)
        ''',
        compare="none",
        note="The same cells drawn as a picture that matplotlib smooths between their centres: Axes.imshow(values, "
             "interpolation=\"bilinear\", extent=(0, columns, rows, 0)) with the heat map's colour map and scale, "
             "over the hidden cells (kept for the colour bar). The smoothing is only in the pixels, which chart_facts "
             "does not compare; tests/test_mpl_gallery_batches_1_2.py checks the picture's numbers and its "
             "interpolation.",
    ),
    Entry(
        word="draw_heatmap",
        option="transparency=",
        data="island",
        ours='''
            table = sdata.get_example("island")
            table.add_column("doubt", "north / 20")
            chart = table.start_chart()
            chart.draw_heatmap(x="east", y="north", value="height", transparency="doubt")
''' + _READ_COLOURS,
        code={"seaborn": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            from matplotlib.colors import to_hex
            df = pd.read_csv("island.csv")
            df["doubt"] = df["north"] / 20
            wide = df.pivot_table(index="north", columns="east", values="height", sort=False)
            doubt = df.pivot_table(index="north", columns="east", values="doubt", sort=False)
            fig, ax = plt.subplots()
            # draw_heatmap(x="east", y="north", value="height", transparency="doubt")
            sns.heatmap(wide, cmap="RdBu_r", center=0, cbar=False, ax=ax)
            mesh = ax.collections[0]
            mesh.set_alpha(1 - doubt.to_numpy())                                     # (1)
            values = np.ma.filled(mesh.get_array(), np.nan).ravel()
            colours = [to_hex(c, keep_alpha=c[3] < 1) for c in mesh.to_rgba(values, alpha=np.ravel(mesh.get_alpha()))]
            pd.DataFrame({"value": values, "colour": colours})
'''},
        compare="table",
        choices=("each cell is as see-through as its value in the column says: 0 is solid, 1 is gone (matplotlib "
                 "alpha = 1 - the value), so uncertain cells fade.",),
        also=_COLOUR_NOTE + "A number (transparency=0.3) makes every cell see-through alike. " + LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option="with_true_spacing=",
        data="made-up",
        ours='''
            chart = sdata.chart({"depth": [1, 2, 5, 1, 2, 5], "day": [0, 0, 0, 3, 3, 3],
                                 "oxygen": [1, 2, 3, 4, 5, 6]})
            chart.draw_heatmap(x="depth", y="day", value="oxygen", with_true_spacing=True)
            drawn = chart.get_numbers_drawn()
            drawn.keep_columns("x", "y", "value")
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            fig, ax = plt.subplots()
            # draw_heatmap(x="depth", y="day", value="oxygen", with_true_spacing=True)
            mesh = ax.pcolormesh([1, 2, 5], [0, 3], [[1, 2, 3], [4, 5, 6]], shading="nearest")  # (1)
            corners = mesh.get_coordinates()
            centres = ((corners[:-1, :-1] + corners[1:, 1:]) / 2).reshape(-1, 2)
            pd.DataFrame({"x": centres[:, 0], "y": centres[:, 1], "value": mesh.get_array().ravel()})
        '''},
        compare="table",
        choices=("each cell sits at its own x and y, with its edges halfway between neighbouring centres and as far "
                 "again at the ends (matplotlib pcolormesh(shading=\"nearest\")), so uneven depths keep their "
                 "distances.",),
        also="chart.get_numbers_drawn() reads back the number of every cell and the middle of the cell, halfway "
             "between its edges (2.5 for the cell of depth 2, whose edges are 1.5 and 3.5). " + LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option="only_non_zero=",
        data="made-up",
        ours='''
            chart = sdata.chart({"column": [0, 1, 2, 0, 1, 2, 0, 1, 2], "row": [0, 0, 0, 1, 1, 1, 2, 2, 2],
                                 "weight": [0, 1, 0, 2, 0, 0, 0, 0, 3]})
            chart.draw_heatmap(x="column", y="row", value="weight", only_non_zero=True)
        ''',
        code={"seaborn": '''
            import numpy as np, matplotlib.pyplot as plt, seaborn as sns
            from matplotlib.colors import ListedColormap
            grid = np.array([[0, 1, 0], [2, 0, 0], [0, 0, 3]])
            fig, ax = plt.subplots()
            # draw_heatmap(x="column", y="row", value="weight", only_non_zero=True)
            shown = (np.abs(grid) > 0).astype(float)                                 # (1)
            sns.heatmap(shown, cmap=ListedColormap(["white", "#0072B2"]), vmin=0, vmax=1, cbar=False, ax=ax)
        '''},
        compare="chart",
        check=("cells",),
        choices=("a cell is shown when its number is not 0, the rule of matplotlib spy(precision=0); empty cells "
                 "count as 0. With only two kinds of cell there is no colour bar.",),
        also="simplydata draws the cells as a heat map (seaborn) with the names of the rows and columns, where spy "
             "draws a picture. " + LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option="with_height_lines=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height", with_height_lines=True)
        ''',
        code={"seaborn": _ISLAND_SNS + '''
            sns.heatmap(wide, cmap="RdBu_r", center=0, cbar=False, ax=ax)
            # draw_heatmap(x="east", y="north", value="height", with_height_lines=True)
            centres = np.arange(15) + 0.5                                            # (1)
            ax.contour(centres, centres, wide.to_numpy(), levels=8, colors="black", linewidths=0.8)  # (2)
        '''},
        compare="chart",
        check=("cells", "shapes"),
        choices=("the lines go through the cell centres (0.5, 1.5 ...), where seaborn puts each cell.",
                 "8 heights chosen by matplotlib, or the steps of use_colour_scale(steps=) when it has them; in the "
                 "colour of the text.",),
        also=LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option="light_from=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_heatmap(x="east", y="north", value="height", light_from="top left")
        ''',
        code={"seaborn": "\n            from matplotlib.colors import LightSource" + _ISLAND_SNS + '''
            sns.heatmap(wide, cmap="RdBu_r", center=0, cbar=False, ax=ax)
            mesh = ax.collections[0]
            # draw_heatmap(x="east", y="north", value="height", light_from="top left")
            light = LightSource(azdeg=315, altdeg=45)                                # (1)
            lit = light.shade(wide.to_numpy(), cmap=mesh.cmap, norm=mesh.norm, blend_mode="overlay")
            ax.imshow(lit, cmap=mesh.cmap, extent=(0, 15, 15, 0), aspect="auto", interpolation="nearest")
            mesh.set_visible(False)
        '''},
        compare="chart",
        check=("cells",),
        choices=("\"top left\" is a light from the compass angle 315 degrees, 45 degrees high (matplotlib "
                 "LightSource), "
                 "blended over the colours (blend_mode=\"overlay\"): slopes facing the light are lighter.",),
        also="The colour bar still explains the colours of the cells under the light. " + LOOK,
    ),
    # ------------------------------------------------------------------ draw_contour: the new options
    Entry(
        word="draw_contour",
        option="with_numbers=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height", with_numbers=True)
        ''',
        code={"matplotlib": _ISLAND + '''
            gx, gy = np.meshgrid(wide.columns, wide.index)
            bands = ax.contourf(gx, gy, wide.to_numpy(dtype=float), levels=10, cmap="viridis")
            # draw_contour(x="east", y="north", z="height", with_numbers=True)
            edges = ax.contour(bands, colors="white", linewidths=0.5, alpha=0.6, linestyles="solid")
            ax.clabel(edges, colors="black", fontsize="small")                      # (1)
        '''},
        compare="chart",
        check=("texts",),
        choices=("the height of each line written on it (matplotlib clabel), in the colour of the text, also on "
                 "filled maps; filled maps leave them out unless asked, line maps write them unless "
                 "with_numbers=False.",),
        also="The numbers written are compared; where they sit, and the gaps they cut in the lines, depend on the "
             "size of the letters. " + LOOK,
    ),
    Entry(
        word="draw_contour",
        option="with_decimals=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height", filled=False, with_decimals=1)
        ''',
        code={"matplotlib": _ISLAND + '''
            gx, gy = np.meshgrid(wide.columns, wide.index)
            # draw_contour(x="east", y="north", z="height", filled=False, with_decimals=1)
            lines = ax.contour(gx, gy, wide.to_numpy(dtype=float), levels=10, cmap="viridis")
            ax.clabel(lines, fmt=lambda v: f"{v:.1f}", fontsize="small")             # (1)
        '''},
        compare="chart",
        check=("texts",),
        choices=("each height written with 1 decimal (clabel fmt=); without with_decimals= matplotlib chooses.",),
        also="The numbers written are compared; where they sit depends on the size of the letters. " + LOOK,
    ),
    Entry(
        word="draw_contour",
        option="hatched=",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height", hatched=True)
        ''',
        compare="none",
        note="The bands of matplotlib contourf(..., hatches=[\"//\", \"\\\\\\\\\", \"xx\", ...]) get a pattern each "
             "(simplydata's set of patterns, as hatched= on bars), so the map reads in black and white. The bands "
             "are the same as without it; the patterns are pixels, which chart_facts does not compare, and "
             "tests/test_mpl_gallery_batches_1_2.py checks the patterns.",
    ),
    Entry(
        word="draw_contour",
        option="only_at=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height", filled=False, only_at=[25, 50], with_numbers=False)
        ''',
        code={"matplotlib": _ISLAND + '''
            gx, gy = np.meshgrid(wide.columns, wide.index)
            # draw_contour(x="east", y="north", z="height", filled=False, only_at=[25, 50], with_numbers=False)
            lines = ax.contour(gx, gy, wide.to_numpy(dtype=float), levels=[25, 50], cmap="viridis")  # (1)
            fig.colorbar(lines, ax=ax, label="height")
        '''},
        compare="chart",
        check=("shapes", "texts", "colour_bars"),
        choices=("only the heights asked for (matplotlib levels=[25, 50]); a single height (only_at=50) gets no "
                 "colour bar, since its number is written on it.",),
        also=LOOK,
    ),
    Entry(
        word="draw_contour",
        option="mark_side=",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_contour(x="east", y="north", z="height", filled=False, only_at=50, mark_side="below")
        ''',
        compare="none",
        note="Short ticks along the line on its lower side: the line set gets matplotlib's path effect "
             "patheffects.withTickedStroke(angle=-135, length=1) (\"above\": angle=135), since matplotlib walks a "
             "level line with the higher side on its left. The ticks are pixels drawn by the path effect, which "
             "chart_facts does not compare; tests/test_mpl_gallery_batches_1_2.py checks the side.",
    ),
    Entry(
        word="draw_surface",
        option="light_from=",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_surface(x="east", y="north", z="height", light_from="top left")
        ''',
        compare="none",
        note="The surface is drawn with lit colours: LightSource(azdeg=315, altdeg=45).shade(z, cmap=, norm=, "
             "blend_mode=\"overlay\") gives a colour for each piece, passed as plot_surface(x, y, z, facecolors=those "
             "colours, shade=False), and the colour bar is made from the colour map and scale. The light is only in "
             "the colours of the pieces, which chart_facts does not compare.",
    ),
    # ------------------------------------------------------------------ draw_lines: the new options
    Entry(
        word="draw_lines",
        option="dashed=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature", dashed=[6, 2])
            import pandas as pd
            # no simplydata word reads a dash pattern yet: matplotlib keeps it as given in the line's
            # _unscaled_dash_pattern (its get_linestyle() writes every pattern as "--")
            line = chart.as_matplotlib().axes[0].lines[0]
            offset, (dash, gap) = line._unscaled_dash_pattern
            pd.DataFrame({"x": line.get_xdata(), "y": line.get_ydata(), "dash": dash, "gap": gap})
        ''',
        code={"seaborn": '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            # draw_lines(x="month_number", y="temperature", dashed=[6, 2])
            sns.lineplot(df, x="month_number", y="temperature", linestyle=(0, (6, 2)), ax=ax)  # (1)
            line = ax.lines[0]
            offset, (dash, gap) = line._unscaled_dash_pattern
            pd.DataFrame({"x": line.get_xdata(), "y": line.get_ydata(), "dash": dash, "gap": gap})
        '''},
        compare="table",
        choices=("your own dash pattern is matplotlib's linestyle=(0, (6, 2)): dashes 6 line widths long with gaps "
                 "of 2 (matplotlib scales them by the width of the line).",),
        also="The points of the line (the average of each month) and its dash pattern are compared. " + LOOK,
    ),
    Entry(
        word="draw_lines",
        option="with_dots_every=",
        data="sensor",
        ours='''
            chart = sdata.chart(sdata.get_example("sensor"))
            chart.draw_lines(x="time", y="signal", with_dots_every=50)
            import pandas as pd
            # no simplydata word reads which points of a line carry a dot yet: matplotlib's markevery= and marker
            line = chart.as_matplotlib().axes[0].lines[0]
            every = line.get_markevery()
            pd.DataFrame({"x of dot": line.get_xdata()[::every], "y of dot": line.get_ydata()[::every],
                          "marker": line.get_marker()})
        ''',
        code={"seaborn": '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("sensor.csv")
            fig, ax = plt.subplots()
            # draw_lines(x="time", y="signal", with_dots_every=50)
            sns.lineplot(df, x="time", y="signal", marker="o", markevery=50, ax=ax)  # (1)
            line = ax.lines[0]
            every = line.get_markevery()
            pd.DataFrame({"x of dot": line.get_xdata()[::every], "y of dot": line.get_ydata()[::every],
                          "marker": line.get_marker()})
        '''},
        compare="table",
        choices=("a dot on every 50th point only: matplotlib plot(..., marker=\"o\", markevery=50), which seaborn "
                 "lineplot passes on.",),
        also="The points that carry a dot, and the dot's shape, are compared. " + LOOK,
    ),
    Entry(
        word="draw_lines",
        option="colour_changes_with=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature", colour_changes_with="rain")
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            from matplotlib.collections import LineCollection
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            # draw_lines(x="month_number", y="temperature", colour_changes_with="rain")
            mean = df.groupby("month_number")[["temperature", "rain"]].mean()        # (1)
            points = np.column_stack([mean.index, mean["temperature"]])
            pieces = LineCollection(np.stack([points[:-1], points[1:]], axis=1), cmap="viridis", linewidths=2)
            pieces.set_array((mean["rain"].to_numpy()[:-1] + mean["rain"].to_numpy()[1:]) / 2)  # (2)
            pieces.set_clim(mean["rain"].min(), mean["rain"].max())                  # (3)
            ax.add_collection(pieces); ax.autoscale_view()
            fig.colorbar(pieces, ax=ax, label="rain")
            ax.set(xlabel="month_number", ylabel="temperature")
        '''},
        compare="chart",
        check=("segments", "colour_bars", "labels"),
        choices=("one point for each x, the average of its rows, for the line and for its colour.",
                 "each piece between two points takes the colour of the average of its two ends (a matplotlib "
                 "LineCollection with array=), on the colour scale of use_colour_scale.",
                 "the colour scale runs from the lowest to the highest value at the points (not at the pieces), as "
                 "for coloured dots.",),
        also="A colour bar names the colour column. " + LOOK,
    ),
    Entry(
        word="draw_lines",
        option="empty_cells=",
        data="made-up",
        ours='''
            chart = sdata.chart({"day": [1, 2, 3, 4, 5, 6, 7], "oxygen": [8.1, 7.9, None, None, 7.2, 7.5, 7.0]})
            chart.draw_lines(x="day", y="oxygen", empty_cells="break the line")
        ''',
        code={"matplotlib": '''
            import numpy as np, matplotlib.pyplot as plt
            fig, ax = plt.subplots()
            # draw_lines(x="day", y="oxygen", empty_cells="break the line")
            ax.plot([1, 2, 3, 4, 5, 6, 7], [8.1, 7.9, np.nan, np.nan, 7.2, 7.5, 7.0], linewidth=2)  # (1)
            ax.set(xlabel="day", ylabel="oxygen")
        '''},
        compare="chart",
        check=("lines", "labels"),
        choices=("the empty values stay in the line as NaN, so matplotlib leaves a gap there; the normal "
                 "empty_cells=\"leave out\" joins the points on both sides (seaborn drops the rows).",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ draw_area and draw_band
    Entry(
        word="draw_area",
        option="joined_by=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_area(x="month_number", y="rain", joined_by="steps")
        ''',
        code={"matplotlib": '''
            import pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            # draw_area(x="month_number", y="rain", joined_by="steps")
            mean = df.groupby("month_number")["rain"].mean()
            ax.fill_between(mean.index, mean, 0, step="post", color="#0072B2", alpha=0.35, linewidth=0)  # (1)
            ax.plot(mean.index, mean, drawstyle="steps-post", color="#0072B2")
        '''},
        compare="chart",
        check=("lines", "shapes"),
        choices=("each value stays until the next x (step=\"post\"), as draw_lines draws its steps, for the edge and "
                 "the filled area alike.",),
        also=LOOK_BUT_COLOURS,
    ),
    Entry(
        word="draw_area",
        option="down_to=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_area(x="month_number", y="temperature", down_to=5)
        ''',
        code={"matplotlib": '''
            import pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
            # draw_area(x="month_number", y="temperature", down_to=5)
            mean = df.groupby("month_number")["temperature"].mean()
            ax.fill_between(mean.index, mean, 5, color="#0072B2", alpha=0.35, linewidth=0)  # (1)
            ax.plot(mean.index, mean, color="#0072B2")
        '''},
        compare="chart",
        check=("lines", "shapes"),
        choices=("the area is filled from the line down (or up) to 5 instead of 0 (fill_between(y, 5); matplotlib "
                 "stairs calls it baseline=).",),
        also=LOOK_BUT_COLOURS,
    ),
    Entry(
        word="draw_area",
        option="stacked=",
        data="growth",
        ours='''
            chart = sdata.chart(sdata.get_example("growth"))
            chart.draw_area(x="year", y="population", colour="country", stacked="stream")
        ''',
        code={"matplotlib": '''
            import pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("growth.csv")
            fig, ax = plt.subplots()
            # draw_area(x="year", y="population", colour="country", stacked="stream")
            wide = df.pivot_table(index="year", columns="country", values="population", sort=False)
            ax.stackplot(wide.index, *[wide[c].fillna(0) for c in wide.columns], labels=wide.columns,
                         alpha=0.85, baseline="weighted_wiggle")                     # (1)
            ax.legend(title="country")
        '''},
        compare="chart",
        check=("shapes", "legend"),
        choices=("\"stream\" piles the groups around a wavy middle line that moves as little as it can (a "
                 "streamgraph, stackplot baseline=\"weighted_wiggle\"); \"around the middle\" piles them evenly "
                 "around 0 (baseline=\"sym\").",),
        also=LOOK_BUT_COLOURS,
    ),
    Entry(
        word="draw_band",
        option="y=",
        data="weather",
        ours='''
            table = sdata.get_example("weather")
            table.keep_rows_where('city == "Frostby"')
            table.add_column("lowest", "temperature - 4")
            table.add_column("highest", "temperature + 4")
            chart = table.start_chart()
            chart.draw_band(y="month_number", between=["lowest", "highest"])
        ''',
        code={"matplotlib": '''
            import pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            df = df[df["city"] == "Frostby"]
            fig, ax = plt.subplots()
            # draw_band(y="month_number", between=["lowest", "highest"])
            ax.fill_betweenx(df["month_number"], df["temperature"] - 4, df["temperature"] + 4,  # (1)
                             alpha=0.25, linewidth=0)
            ax.set_ylabel("month_number")
        '''},
        compare="chart",
        check=("shapes", "labels"),
        choices=("y= lays the band on its side: along y, between a left and a right edge (matplotlib "
                 "fill_betweenx), for a depth profile.",),
        also=LOOK_BUT_COLOURS,
    ),
    # ------------------------------------------------------------------ the hat graph
    Entry(
        word="draw_bars",
        option="drawn_as=",
        data="weather",
        ours='''
            table = sdata.get_example("weather")
            table.keep_rows_where('city != "Frostby"')
            chart = table.start_chart()
            chart.draw_bars(x="month", y="rain", colour="city", drawn_as="hats")
        ''',
        code={"matplotlib": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt
            df = pd.read_csv("weather.csv")
            wide = df[df["city"] != "Frostby"].pivot_table(index="month", columns="city", values="rain", sort=False)
            fig, ax = plt.subplots()
            # draw_bars(x="month", y="rain", colour="city", drawn_as="hats")
            first, second = wide.iloc[:, 0], wide.iloc[:, 1]                        # (1)
            where = np.arange(len(wide))
            ax.bar(where, first, width=0.6, label=wide.columns[0])
            ax.bar(where, second - first, bottom=first, width=0.6, fill=False, linewidth=2,  # (2)
                   label=wide.columns[1])
            ax.set_xticks(where, wide.index); ax.set(xlabel="month", ylabel="rain")
        '''},
        compare="chart",
        check=("bars", "ticks", "labels"),
        choices=("the first group (in the order of the table) is the base bar and the second the hat; the bars are "
                 "0.6 of the room for each x wide.",
                 "the hat is an open box from the top of the base bar to the second group's value (bottom= the first "
                 "values, fill=False), so it shows the change, up or down (a hat graph, Witt 2019).",),
        also="The legend shows a filled box for the base and an open one for the hat. " + LOOK_BUT_COLOURS,
    ),
    # ------------------------------------------------------------------ draw_error_bars: the new options
    _error_entry("column_x=", 'draw_error_bars(column="spread", column_x="spread")', '''
            ax.errorbar(df["month_number"], df["temperature"], yerr=df["spread"],
                        xerr=df["spread"], **bars)                                  # (1)
''', choices=("column_x= gives error bars along x (matplotlib xerr=), with column= those along y.",)),
    _error_entry("column=", 'draw_error_bars(column=["low spread", "spread"])', '''
            ax.errorbar(df["month_number"], df["temperature"], yerr=[df["spread"] / 2, df["spread"]],  # (1)
                        **bars)
''', before='            table.add_column("low spread", "spread / 2")\n',
        choices=("two columns are the size below and the size above each point (matplotlib yerr=[below, above]).",)),
    _error_entry("every=", 'draw_error_bars(column="spread", every=3)', '''
            ax.errorbar(df["month_number"], df["temperature"], yerr=df["spread"], errorevery=3,  # (1)
                        **bars)
''', choices=("a bar on every 3rd point only, starting with the first (matplotlib errorevery=3).",)),
    _error_entry("with_arrow=", 'draw_error_bars(column="spread", with_arrow="down")', '''
            ax.errorbar(df["month_number"], df["temperature"], yerr=df["spread"], uplims=True,  # (1)
                        **bars)
''', check=("segments", "line_styles"), choices=(
        "\"down\" says each value is only a limit, the true value at most this: matplotlib uplims=True draws the bar "
        "down from the point, ending in an arrow; \"up\" is lolims=True.",),
        also="A column of \"down\", \"up\" or nothing gives each row its own arrow. "),
    _error_entry("drawn_as=", 'draw_error_bars(column="spread", column_x="spread", drawn_as="rectangles")', '''
            boxes = [Rectangle((x - e, y - e), 2 * e, 2 * e)                          # (1)
                     for x, y, e in zip(df["month_number"], df["temperature"], df["spread"])]
            ax.add_collection(PatchCollection(boxes, facecolor="#0072B2", alpha=0.3, edgecolor="none", zorder=2))
            ax.autoscale_view()
'''.replace("            boxes", "            from matplotlib.collections import PatchCollection\n"
            "            from matplotlib.patches import Rectangle\n            boxes", 1),
        check=("shapes",), choices=(
            "each error is a see-through rectangle (alpha 0.3) from x - the x error to x + the x error and from y - "
            "the y error to y + the y error (a matplotlib PatchCollection of Rectangles), in its group's colour.",)),
    # ------------------------------------------------------------------ spectra
    Entry(
        word="table.find_spectrum_of",
        option="show=",
        data="sensor",
        ours='''
            table = sdata.get_example("sensor")
            table.find_spectrum_of("signal", sorted_by="time", show="angle")
        ''',
        code={"NumPy": '''
            import numpy as np, pandas as pd
            y = pd.read_csv("sensor.csv").sort_values("time")["signal"].to_numpy()
            # find_spectrum_of("signal", sorted_by="time", show="angle")
            f = np.fft.rfftfreq(len(y), d=0.005)
            angle = np.degrees(np.angle(np.fft.rfft(y)))                             # (1)
            with np.errstate(divide="ignore"):
                every = 1 / f
            pd.DataFrame({"frequency": f, "repeats every": every, "angle": angle})
        '''},
        compare="table",
        choices=("the angle of each frequency of the one-sided Fourier transform of the readings as they are (no "
                 "window, nothing taken away), in degrees from -180 to 180: matplotlib angle_spectrum(window="
                 "window_none) gives the same in radians; show=\"phase\" unwraps it (numpy unwrap).",),
        also="simplydata also prints a sentence saying what the angle is.",
    ),
    Entry(
        word="draw_spectrum",
        option="show=",
        data="sensor",
        ours='''
            chart = sdata.chart(sdata.get_example("sensor"))
            chart.draw_spectrum("signal", "vibration", sorted_by="time", show="coherence")
        ''',
        code={"SciPy": _SENSOR + '''
            # draw_spectrum("signal", "vibration", sorted_by="time", show="coherence")
            piece = 256 if len(a) >= 256 * 4.5 else int(len(a) // 4.5)                # (1)
            f, c = signal.coherence(a, b, fs=1 / 0.005, window="hann", nperseg=piece,  # (2)
                                    noverlap=piece // 2, detrend="constant")
            fig, ax = plt.subplots()
            ax.plot(f[f > 0], c[f > 0])
            ax.set_ylim(0, 1.02); ax.set(xlabel="frequency", ylabel="coherence")
        '''},
        compare="chart",
        check=("lines", "labels", "limits", "scales"),
        choices=("pieces of 256 readings when there are at least 1152, otherwise the readings / 4.5 (here 222), as "
                 "numbers.find_coherence_with.",
                 "Welch's method (SciPy signal.coherence, as numbers.find_coherence_with; matplotlib cohere draws the "
                 "same kind of curve with other defaults: no overlap, nothing taken away): Hann window, pieces "
                 "overlapping by half, the mean of each piece taken away; from 0 (unrelated) to 1 (moving together) "
                 "at each frequency, frequency 0 left out.",),
        also="show=\"cross power\" draws the size of SciPy signal.csd on a log scale; show=\"angle\" and \"phase\" on "
             "one column draw the angles of table.find_spectrum_of. " + LOOK,
    ),
    # ------------------------------------------------------------------ one colour bar for several charts
    _page_entry("put_in_rows_and_columns", 1, 2),
    _page_entry("put_side_by_side", 1, 2),
    _page_entry("put_one_above_other", 2, 1),
    Entry(
        word="draw_one_chart_for_each_group_in",
        option="with_one_colour_bar=",
        data="island",
        ours='''
            table = sdata.get_example("island")
            table.add_column("half", "north // 8")
            chart = table.start_chart()
            chart.draw_heatmap(x="east", y="north", value="height")
            chart.draw_one_chart_for_each_group_in("half", same_y=False, with_one_colour_bar=True)
        ''',
        code={"seaborn": _ISLAND_SNS.replace("fig, ax = plt.subplots()", "fig, axes = plt.subplots(1, 2)") + '''
            # draw_one_chart_for_each_group_in("half", same_y=False, with_one_colour_bar=True)
            half = np.nanmax(np.abs(wide.to_numpy()))                                # (1)
            for ax, rows in zip(axes, (wide.iloc[:8], wide.iloc[8:])):
                sns.heatmap(rows, cmap="RdBu_r", vmin=-half, vmax=half, cbar=False, ax=ax)
            fig.colorbar(axes[0].collections[0], ax=axes, label="height")            # (2)
        '''},
        compare="chart",
        check=("cells",),
        choices=("every small chart gets the same ends on its colour scale, the widest of them all (here centred on "
                 "0, as each was), so one colour is one number in every chart.",
                 "one colour bar beside them all (matplotlib Figure.colorbar(ax=every panel)); \"each row\" and "
                 "\"each column\" give each row or column its own.",),
        also="The cells of the first small chart are compared: their numbers, colour map and the shared ends. " + LOOK,
    ),
]


def _tidy(entry):
    """The pieces above are joined with their own line ends: the empty lines that leaves inside a block go."""
    import dataclasses

    def tight(code):
        return "\n".join(line for line in code.split("\n") if line.strip()) + "\n"

    return dataclasses.replace(entry, ours=tight(entry.ours), code={k: tight(v) for k, v in entry.code.items()})


ENTRIES = [_tidy(entry) for entry in ENTRIES]
