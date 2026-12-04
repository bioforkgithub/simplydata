"""matplotlib gallery, batches 5 and 6 (names approved by Manish on 2026-11-29): 3D charts, triangle meshes, vector
fields (flow arrows), Sankey bands and specialty charts, drawn with matplotlib, NumPy and SciPy. As in charts.py, the
chart's data are compared, not its pixels: the corners of 3D shapes and the ends of 3D lines, the arrows of a vector
field (where they start and their parts), the words of a table inside the chart. Where what a word or option changes
is only seen in pixels or in a setting chart_facts does not read (the perspective of a 3D chart, colours blended
across a triangle), the entry says so and compares nothing (compare="none")."""

from . import Entry
from .charts import LOOK

_BLUE = "#0072B2"  # the first of simplydata's usual colours (Okabe-Ito blue)
_IMPORT = "            import numpy as np, pandas as pd, matplotlib.pyplot as plt\n"
_3D = '            ax = plt.figure().add_subplot(projection="3d")\n'
_GRID = _IMPORT + '''            df = pd.read_csv("island.csv")
            wide = df.pivot(index="north", columns="east", values="height")
            gx, gy = np.meshgrid(wide.columns, wide.index)
            gz = wide.to_numpy(dtype=float)
''' + _3D
_LABELS_3D = '            ax.set(xlabel="east", ylabel="north", zlabel="height")\n'
_BAR_3D = '            ax.figure.colorbar({0}, ax=ax, shrink=0.6, pad=0.1, label="{1}")\n'
_WEATHER_PARTS = _IMPORT + '''            df = pd.read_csv("weather.csv")
            df["wind_to"] = (df["wind_direction"] + 180) % 360  # the wind is given as where it came from
            way = np.deg2rad(df["wind_to"])
            u, v = df["wind_speed"] * np.sin(way), df["wind_speed"] * np.cos(way)
            fig, ax = plt.subplots()
'''
_PARTS = '''
            island = sdata.get_example("island")
            island.add_column("u", "7 - north")
            island.add_column("v", "east - 7")
            chart = sdata.chart(island)
'''


def _island(step):
    return f'''
            chart = sdata.chart(sdata.get_example("island"))
            chart.{step}
'''


def _code(*parts):
    return "".join(p if p.endswith("\n") else p + "\n" for p in parts)


ENTRIES = [
    # ------------------------------------------------------------------ 3D level lines
    Entry(
        word="draw_contour_3d",
        data="island",
        ours=_island('draw_contour_3d(x="east", y="north", z="height")'),
        code={"matplotlib": _code(_GRID, '''
            # draw_contour_3d(x="east", y="north", z="height")
            bands = ax.contourf(gx, gy, gz, levels=10, cmap="viridis")          # (1)''', _LABELS_3D,
                                  _BAR_3D.format("bands", "height"))},
        compare="chart",
        check=("in_3d", "shapes", "colour_bars"),
        choices=("filled bands at their own height, 10 levels chosen by matplotlib, as draw_contour; a full grid "
                 "is drawn with contourf, scattered points with tricontourf on matplotlib's Delaunay triangles.",),
        also="filled=False draws the lines alone (contour). " + LOOK,
    ),
    Entry(
        word="draw_contour_3d",
        option='drawn_as="ribbons"',
        data="island",
        ours=_island('draw_contour_3d(x="east", y="north", z="height", filled=False, drawn_as="ribbons")'),
        code={"matplotlib": _code(_GRID, '''
            # draw_contour_3d(x="east", y="north", z="height", filled=False, drawn_as="ribbons")
            lines = ax.contour(gx, gy, gz, levels=10, cmap="viridis", extend3d=True)  # (1)''', _LABELS_3D,
                                  _BAR_3D.format("lines", "height"))},
        compare="chart",
        check=("in_3d", "faces_3d", "colour_bars"),
        choices=("each level line pulled out into a ribbon that reaches down (matplotlib extend3d=True); it needs "
                 "filled=False, since matplotlib pulls out lines, not bands.",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ sticks and cubes
    Entry(
        word="draw_sticks_3d",
        data="stations",
        ours='''
            chart = sdata.chart(sdata.get_example("stations"))
            chart.draw_sticks_3d(x="east", y="north", z="zinc")
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("stations.csv")\n', _3D, f'''
            # draw_sticks_3d(x="east", y="north", z="zinc")
            sticks = ax.stem(df["east"], df["north"], df["zinc"], linefmt="-", markerfmt="o", basefmt=" ")  # (1)
            sticks.markerline.set_color("{_BLUE}")
            sticks.stemlines.set_color("{_BLUE}")
            ax.set(xlabel="east", ylabel="north", zlabel="zinc")''')},
        compare="chart",
        check=("lines_3d", "in_3d"),
        choices=("each stick stands on 0 (no base line drawn), with a dot on top, in the chart's first colour.",),
        also="colour=\"area\" draws one stem set per group, in the group's colour, with a legend. " + LOOK,
    ),
    Entry(
        word="draw_cubes_3d",
        data="island",
        ours='''
            island = sdata.get_example("island")
            island.add_column("level", "height // 30")
            chart = sdata.chart(island)
            chart.draw_cubes_3d(x="east", y="north", z="level")
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            df = pd.read_csv("island.csv")
            df["level"] = df["height"] // 30
            # draw_cubes_3d(x="east", y="north", z="level")
            places = df[["east", "north", "level"]].to_numpy(dtype=int)
            low = places.min(axis=0)
            filled = np.zeros(tuple(places.max(axis=0) - low + 1), dtype=bool)
            filled[tuple((places - low).T)] = True
            corners = [c + k - 0.5 for c, k in zip(np.indices(np.array(filled.shape) + 1), low)]  # (1)''', _3D, f'''
            ax.voxels(*corners, filled, facecolors="{_BLUE}", edgecolors="#00446b", linewidth=0.3)
            ax.set(xlabel="east", ylabel="north", zlabel="level")''')},
        compare="chart",
        check=("faces_3d", "in_3d"),
        choices=("each cube is centred on its whole-number place (corners at half-way), so the axes show the "
                 "table's own numbers; the edges are a darker shade of the cube's colour.",),
        also="colour= gives each group its own colour, or a colour scale for a column of many numbers. " + LOOK,
    ),
    Entry(
        word="draw_cubes_3d",
        option='drawn_as="outside faces"',
        ours='''
            chart = sdata.chart({"i": [1, 1, 1, 1, 2, 2, 2, 2], "j": [1, 1, 2, 2, 1, 1, 2, 2],
                                 "k": [1, 2, 1, 2, 1, 2, 1, 2], "value": [1.0, 2, 3, 4, 5, 6, 7, 8]})
            chart.draw_cubes_3d(x="i", y="j", z="k", colour="value", drawn_as="outside faces")
        ''',
        compare="none",
        note="The values of the three faces of the box seen from the usual angle, filled smoothly: matplotlib "
             "Axes3D.contourf on the top face (zdir=\"z\", offset= the highest z), the front face (zdir=\"y\", "
             "offset= the lowest y) and the right face (zdir=\"x\", offset= the highest x), with one colour scale "
             "and its bar. chart_facts reads no filled level bands thrown onto the faces of a 3D box, so nothing is "
             "compared here; tests/test_mpl_gallery_batches_5_6.py checks the three filled sets.",
    ),
    # ------------------------------------------------------------------ flow arrows
    Entry(
        word="draw_flow_arrows",
        data="island",
        ours=_island('draw_flow_arrows(x="east", y="north", slope_of="height")'),
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("island.csv")
            wide = df.pivot(index="north", columns="east", values="height")
            gx, gy = np.meshgrid(wide.columns, wide.index)
            # draw_flow_arrows(x="east", y="north", slope_of="height")
            up_y, up_x = np.gradient(wide.to_numpy(dtype=float), wide.index, wide.columns)   # (1)
            fig, ax = plt.subplots()
            ax.quiver(gx.ravel(), gy.ravel(), up_x.ravel(), up_y.ravel(), color="{_BLUE}")
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("arrows",),
        choices=("slope_of= on a full grid: NumPy gradient (central differences inside, one-sided at the edges) in "
                 "the units of x and y, so each arrow points uphill and is longer where it is steeper; on "
                 "scattered points the slope of matplotlib's CubicTriInterpolator (kind \"min_E\") at each point.",),
        also="part_x= and part_y= give the arrows themselves; direction= and speed= turn compass degrees into the "
             "parts. " + LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option="part_x=",
        data="island",
        ours=_PARTS + '            chart.draw_flow_arrows(x="east", y="north", part_x="u", part_y="v")\n',
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("island.csv")
            fig, ax = plt.subplots()
            # draw_flow_arrows(x="east", y="north", part_x="u", part_y="v")
            ax.quiver(df["east"], df["north"], 7 - df["north"], df["east"] - 7, color="{_BLUE}")
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("arrows",),
        also="Rows with an empty place or part are left out. x_part= and y_part= are other names. " + LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option="direction=",
        data="weather",
        ours='''
            weather = sdata.get_example("weather")
            weather.add_column("wind_to", "(wind_direction + 180) % 360")
            chart = sdata.chart(weather)
            chart.draw_flow_arrows(x="month_number", y="temperature", direction="wind_to", speed="wind_speed")
        ''',
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("weather.csv")
            df["wind_to"] = (df["wind_direction"] + 180) % 360  # the wind is given as where it came from
            # draw_flow_arrows(x="month_number", y="temperature", direction="wind_to", speed="wind_speed")
            way = np.deg2rad(df["wind_to"])
            u, v = df["wind_speed"] * np.sin(way), df["wind_speed"] * np.cos(way)  # (1)
            fig, ax = plt.subplots()
            ax.quiver(df["month_number"], df["temperature"], u, v, color="{_BLUE}")
            ax.set(xlabel="month_number", ylabel="temperature")''')},
        compare="chart",
        check=("arrows",),
        choices=("direction= is compass degrees the way the flow goes (0 north, up; 90 east, right): the part "
                 "along x is speed x sin(direction), along y speed x cos(direction). The weather example's "
                 "wind_direction is where the wind came from (as draw_wind_rose reads it), so 180 is added first, "
                 "in a column of your own (wind_to).",),
        also=LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option='drawn_as="wind barbs"',
        data="weather",
        ours='''
            weather = sdata.get_example("weather")
            weather.add_column("wind_to", "(wind_direction + 180) % 360")
            chart = sdata.chart(weather)
            chart.draw_flow_arrows(x="month_number", y="temperature", direction="wind_to", speed="wind_speed",
                                   drawn_as="wind barbs")
        ''',
        code={"matplotlib": _code(_WEATHER_PARTS, f'''
            # draw_flow_arrows(..., drawn_as="wind barbs")
            ax.barbs(df["month_number"], df["temperature"], u, v, color="{_BLUE}")
            ax.set(xlabel="month_number", ylabel="temperature")''')},
        compare="chart",
        check=("arrows",),
        also="\"barbs\" is accepted too. A long feather is 10, a short one 5 and a flag 50, in the units of the "
             "speed. " + LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option='drawn_as="flow lines"',
        data="island",
        ours=_island('draw_flow_arrows(x="east", y="north", slope_of="height", drawn_as="flow lines")'),
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("island.csv")
            wide = df.pivot(index="north", columns="east", values="height")
            gx, gy = np.meshgrid(wide.columns, wide.index)
            up_y, up_x = np.gradient(wide.to_numpy(dtype=float), wide.index, wide.columns)
            fig, ax = plt.subplots()
            # draw_flow_arrows(x="east", y="north", slope_of="height", drawn_as="flow lines")
            ax.streamplot(gx, gy, up_x, up_y, color="{_BLUE}", density=1.2, linewidth=1.0)  # (1)
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("segments",),
        choices=("matplotlib streamplot needs an evenly spaced grid: points that make one are used as they are, "
                 "others are joined into a 50 x 50 grid by straight-line interpolation (SciPy griddata); "
                 "density=1.2 and thin lines (1 point).",),
        also="colour_changes_with=\"speed\" colours the lines by their speed, with a colour bar. " + LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option="legend_arrow=",
        data="weather",
        ours='''
            weather = sdata.get_example("weather")
            weather.add_column("wind_to", "(wind_direction + 180) % 360")
            chart = sdata.chart(weather)
            chart.draw_flow_arrows(x="month_number", y="temperature", direction="wind_to", speed="wind_speed",
                                   legend_arrow=10, unit="km/h")
        ''',
        code={"matplotlib": _code(_WEATHER_PARTS, f'''
            # draw_flow_arrows(..., legend_arrow=10, unit="km/h")
            arrows = ax.quiver(df["month_number"], df["temperature"], u, v, color="{_BLUE}")
            ax.quiverkey(arrows, 0.80, 0.04, 10, "10 km/h", labelpos="E", coordinates="axes")   # (1)
            ax.set(xlabel="month_number", ylabel="temperature")''')},
        compare="chart",
        check=("arrows",),
        choices=("the key arrow sits inside the bottom right corner of the chart, its words (the length and the "
                 "unit) on its right.",),
        also=LOOK,
    ),
    Entry(
        word="draw_flow_arrows",
        option="at_true_length=",
        data="island",
        ours=_PARTS + ('            chart.draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", '
                       'at_true_length=True)\n'),
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("island.csv")
            fig, ax = plt.subplots()
            # draw_flow_arrows(x="east", y="north", part_x="u", part_y="v", at_true_length=True)
            ax.quiver(df["east"], df["north"], 7 - df["north"], df["east"] - 7, color="{_BLUE}",
                      angles="xy", scale_units="xy", scale=1)
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("arrows",),
        also="Each arrow is as long as its parts in the units of the axes. " + LOOK,
    ),
    Entry(
        word="draw_flow_arrows_3d",
        data="island",
        ours=_PARTS.replace("chart = sdata.chart(island)", 'island.add_column("w", "height / 50")\n'
                            "            chart = sdata.chart(island)")
        + ('            chart.draw_flow_arrows_3d(x="east", y="north", z="height", part_x="u", part_y="v", '
           'part_z="w")\n'),
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("island.csv")\n', _3D, f'''
            # draw_flow_arrows_3d(x="east", y="north", z="height", part_x="u", part_y="v", part_z="w")
            ax.quiver(df["east"], df["north"], df["height"], 7 - df["north"], df["east"] - 7, df["height"] / 50,
                      color="{_BLUE}", arrow_length_ratio=0.3)                                    # (1)
            ax.set(xlabel="east", ylabel="north", zlabel="height")''')},
        compare="chart",
        check=("lines_3d", "in_3d"),
        choices=("each arrow as long as its parts in the units of the axes (matplotlib length=1, normalize=False), "
                 "its head 0.3 of its length.",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ log z
    Entry(
        word="use_log_scale_z",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.use_log_scale_z()
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("marks.csv")\n', _3D, f'''
            # use_log_scale_z()
            ax.set_zscale("log")                                                               # (1)
            ax.scatter(df["hours"], df["height"], df["marks"], color="{_BLUE}", depthshade=False)
            ax.set(xlabel="hours", ylabel="height", zlabel="marks")''')},
        compare="chart",
        check=("in_3d",),
        choices=("the numbers on the log axis are written plainly (2, 20, 200, as on flat charts), not as "
                 "\"2 x 10^1\"; matplotlib's own choice of which ticks get a number is kept.",),
        also="Zero or a number below it stops the chart with a plain message. " + LOOK,
    ),
    Entry(
        word="use_log_scale_z",
        option="through_zero=",
        data="island",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_dots_3d(x="east", y="north", z="height")
            chart.use_log_scale_z(through_zero=True)
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("island.csv")\n', _3D, f'''
            # use_log_scale_z(through_zero=True)
            ax.set_zscale("symlog")
            ax.scatter(df["east"], df["north"], df["height"], color="{_BLUE}", depthshade=False)
            ax.set(xlabel="east", ylabel="north", zlabel="height")''')},
        compare="chart",
        check=("in_3d",),
        also="Straight close to 0 and a log scale further out, on both sides. " + LOOK,
    ),
    # the z-axis sibling of use_scale_x and use_scale_y (pilot fixes, 2026-12-03)
    Entry(
        word="use_scale_z",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.use_scale_z("asinh")
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("marks.csv")\n', _3D, f'''
            ax.scatter(df["hours"], df["height"], df["marks"], color="{_BLUE}", depthshade=False)
            ax.set(xlabel="hours", ylabel="height", zlabel="marks")
            # use_scale_z("asinh"): after the dots, as the word runs
            ax.set_zscale("asinh")''')},
        compare="chart",
        check=("in_3d",),
        also="\"square root\" and \"logit\" are set as on use_scale_y; \"even\" takes a scale back. " + LOOK,
    ),
    # ------------------------------------------------------------------ triangles
    Entry(
        word="draw_triangles_between_points",
        data="stations",
        ours='''
            chart = sdata.chart(sdata.get_example("stations"))
            chart.draw_triangles_between_points(x="east", y="north")
        ''',
        code={"matplotlib": _code(_IMPORT, f'''
            from matplotlib.tri import Triangulation
            df = pd.read_csv("stations.csv")
            fig, ax = plt.subplots()
            # draw_triangles_between_points(x="east", y="north")
            mesh = Triangulation(df["east"], df["north"])                                # (1)
            ax.triplot(mesh, color="{_BLUE}", linewidth=1.0, marker="o", markersize=3)
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("lines",),
        choices=("the triangles with no point inside any triangle's circle (Delaunay, matplotlib's Triangulation), "
                 "drawn as thin lines with a small dot at each point.",),
        also=LOOK,
    ),
    Entry(
        word="draw_triangles_between_points",
        option="triangles_from=",
        data="stations",
        ours='''
            stations = sdata.get_example("stations")
            triangles = stations.find_triangles_between_points(x="east", y="north")
            chart = sdata.chart(stations)
            chart.draw_triangles_between_points(x="east", y="north", triangles_from=triangles)
        ''',
        code={"matplotlib": _code(_IMPORT, f'''
            from matplotlib.tri import Triangulation
            from scipy.spatial import Delaunay
            df = pd.read_csv("stations.csv")
            corners = Delaunay(df[["east", "north"]].to_numpy(dtype=float)).simplices   # the table's corners
            fig, ax = plt.subplots()
            # draw_triangles_between_points(x="east", y="north", triangles_from=triangles)
            mesh = Triangulation(df["east"], df["north"], triangles=corners)
            ax.triplot(mesh, color="{_BLUE}", linewidth=1.0, marker="o", markersize=3)
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("lines",),
        also="The table's corners are row numbers from 1 (\"corner 1\" ... \"corner 3\"). " + LOOK,
    ),
    Entry(
        word="draw_triangles_between_points",
        option="colour=",
        data="stations",
        ours='''
            chart = sdata.chart(sdata.get_example("stations"))
            chart.draw_triangles_between_points(x="east", y="north", colour="zinc")
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            from matplotlib.tri import Triangulation
            df = pd.read_csv("stations.csv")
            fig, ax = plt.subplots()
            # draw_triangles_between_points(x="east", y="north", colour="zinc")
            mesh = Triangulation(df["east"], df["north"])
            cells = ax.tripcolor(mesh, df["zinc"], shading="flat", cmap="viridis",         # (1)
                                 vmin=df["zinc"].min(), vmax=df["zinc"].max())              # (2)
            ax.triplot(mesh, color="black", linewidth=0.4, alpha=0.5)
            fig.colorbar(cells, ax=ax, label="zinc")
            ax.set(xlabel="east", ylabel="north")''')},
        compare="chart",
        check=("shapes", "colour_bars"),
        choices=("each triangle takes the average of its three corners (matplotlib tripcolor shading=\"flat\"), "
                 "with the edges drawn faintly over it.",
                 "the colour scale runs from the smallest to the biggest value at the points (matplotlib alone "
                 "would scale it to the triangles' averages), so the colour bar shows the numbers of the table.",),
        also="smoothed=True blends the colours between the corners instead (shading=\"gouraud\"). " + LOOK,
    ),
    Entry(
        word="draw_triangles_between_points",
        option="smoothed=",
        ours='''
            chart = sdata.chart(sdata.get_example("stations"))
            chart.draw_triangles_between_points(x="east", y="north", colour="zinc", smoothed=True)
        ''',
        compare="none",
        note="matplotlib tripcolor(shading=\"gouraud\"): the colour is blended across each triangle from its three "
             "corners, instead of one colour per triangle. The blend is only in the pixels, which chart_facts does "
             "not compare; tests/test_mpl_gallery_batches_5_6.py checks that the blended mesh is drawn.",
    ),
    # ------------------------------------------------------------------ Sankey
    Entry(
        word="draw_flow_bands",
        ours='''
            flows = sdata.table({"source": ["coal", "gas", "power", "power"],
                                 "use": ["power", "power", "homes", "lost"], "kWh": [60, 40, 70, 30]})
            chart = sdata.chart(flows)
            chart.draw_flow_bands(links_from="source", links_to="use", strength="kWh")
        ''',
        code={"matplotlib": _code(_IMPORT, f'''
            from matplotlib.sankey import Sankey
            fig, ax = plt.subplots()
            # draw_flow_bands(links_from="source", links_to="use", strength="kWh")
            flows = [60, 40, -70, -30]                       # bands in (+) and out (-) of "power"   (1)
            sankey = Sankey(ax=ax, scale=1 / 100, unit="", format="%G", gap=0.25, offset=0.15)          # (2)
            sankey.add(flows=flows, labels=["coal", "gas", "homes", "lost"], orientations=[0, 1, 0, 1],  # (3)
                       facecolor="{_BLUE}", edgecolor="{_BLUE}", alpha=0.8)
            sankey.finish()''')},
        compare="chart",
        check=("shapes", "texts"),
        choices=("one piece for each place that gets bands and sends them on, joined to the place it gets its flow "
                 "from (prior=, connect=); a start with one band out is a named band in, an end a named band out.",
                 "the widest piece is 1 wide (scale = 1 / the largest total), so any amounts fit the chart.",
                 "the first band in and out goes straight on, the others from above and below in turn.",),
        also="Each row of the table is one band; without strength= each row counts 1. A flow that splits and joins "
             "again, or a loop, is refused with a pointer to chart.as_matplotlib(). " + LOOK,
    ),
    # ------------------------------------------------------------------ draw_surface: new options and values
    Entry(
        word="draw_surface",
        option="colour=",
        data="island",
        ours=_island('draw_surface(x="east", y="north", z="height", colour="steelblue")'),
        code={"matplotlib": _code(_GRID, '''
            # draw_surface(x="east", y="north", z="height", colour="steelblue")
            ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, color="steelblue")''', _LABELS_3D)},
        compare="chart",
        check=("faces_3d", "in_3d"),
        also="One colour, so no colour bar. " + LOOK,
    ),
    Entry(
        word="draw_surface",
        option="with_height_bands=",
        data="island",
        ours=_island('draw_surface(x="east", y="north", z="height", with_height_bands="floor and walls")'),
        code={"matplotlib": _code(_GRID, '''
            # draw_surface(x="east", y="north", z="height", with_height_bands="floor and walls")
            kw = dict(cmap="viridis", vmin=np.nanmin(gz), vmax=np.nanmax(gz))
            surface = ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, **kw)
            for way, at in (("z", gz.min()), ("x", gx.min()), ("y", gy.max())):               # (1)
                ax.contourf(gx, gy, gz, zdir=way, offset=at, levels=10, **kw)
            ax.set(xlim=gx[0, [0, -1]], ylim=gy[[0, -1], 0], xlabel="east", ylabel="north", zlabel="height")''',
                                  _BAR_3D.format("surface", "height"))},
        compare="chart",
        check=("shapes", "in_3d", "colour_bars"),
        choices=("the floor is the lowest height; the walls are the two seen behind the surface from the usual "
                 "angle: the one at the smallest x and the one at the largest y.",),
        also="\"floor\" (or True) and \"walls\" draw one or the other. " + LOOK,
    ),
    Entry(
        word="draw_surface",
        option='with_height_lines="floor and walls"',
        data="island",
        ours=_island('draw_surface(x="east", y="north", z="height", with_height_lines="floor and walls")'),
        code={"matplotlib": _code(_GRID, '''
            # draw_surface(x="east", y="north", z="height", with_height_lines="floor and walls")
            kw = dict(cmap="viridis", vmin=np.nanmin(gz), vmax=np.nanmax(gz))
            surface = ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, **kw)
            for way, at in (("z", gz.min()), ("x", gx.min()), ("y", gy.max())):
                ax.contour(gx, gy, gz, zdir=way, offset=at, levels=10, **kw)
            ax.set(xlim=gx[0, [0, -1]], ylim=gy[[0, -1], 0], xlabel="east", ylabel="north", zlabel="height")''',
                                  _BAR_3D.format("surface", "height"))},
        compare="chart",
        check=("shapes", "in_3d", "colour_bars"),
        also="On the walls the lines show the shape of the surface seen from the side. " + LOOK,
    ),
    Entry(
        word="draw_surface",
        option="triangles_from=",
        data="island",
        ours=_island('draw_surface(x="east", y="north", z="height", triangles_from=["east", "north"])'),
        code={"matplotlib": _code(_IMPORT, '''
            from matplotlib.tri import Triangulation
            df = pd.read_csv("island.csv")''', _3D, '''
            # draw_surface(x="east", y="north", z="height", triangles_from=["east", "north"])
            mesh = Triangulation(df["east"], df["north"])        # the triangles of the two columns named
            ax.plot_trisurf(df["east"], df["north"], df["height"], triangles=mesh.triangles, cmap="viridis",
                            vmin=df["height"].min(), vmax=df["height"].max(), linewidth=0.2, antialiased=True)
            ax.set(xlabel="east", ylabel="north", zlabel="height")''')},
        compare="chart",
        check=("in_3d",),
        also="Two other columns (an angle and a width) make a strip or a ring that bends back over itself; a table "
             "of triangles from table.find_triangles_between_points works too. " + LOOK,
    ),
    Entry(
        word="draw_surface",
        option='as_wires="along x"',
        data="island",
        ours=_island('draw_surface(x="east", y="north", z="height", as_wires="along x")'),
        code={"matplotlib": _code(_GRID, f'''
            # draw_surface(x="east", y="north", z="height", as_wires="along x")
            ax.plot_wireframe(gx, gy, gz, color="{_BLUE}", linewidth=0.8, rcount=50, ccount=0)   # (1)''',
                                  _LABELS_3D)},
        compare="chart",
        check=("lines_3d", "in_3d"),
        choices=("only the lines that run along x (one for each y: matplotlib ccount=0); \"along y\" the others "
                 "(rcount=0).",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ draw_contour(smoothed=)
    Entry(
        word="draw_contour",
        option="smoothed=",
        data="stations",
        ours='''
            chart = sdata.chart(sdata.get_example("stations"))
            chart.draw_contour(x="east", y="north", z="zinc", smoothed=True)
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            from matplotlib.tri import CubicTriInterpolator, TriAnalyzer, Triangulation, UniformTriRefiner
            df = pd.read_csv("stations.csv")
            # draw_contour(x="east", y="north", z="zinc", smoothed=True)
            mesh, zinc = Triangulation(df["east"], df["north"]), df["zinc"].to_numpy(dtype=float, copy=True)
            mesh.set_mask(TriAnalyzer(mesh).get_flat_tri_mask(min_circle_ratio=0.01))        # (1)
            finer, values = UniformTriRefiner(mesh).refine_field(                            # (2)
                zinc, subdiv=3, triinterpolator=CubicTriInterpolator(mesh, zinc, kind="min_E"))
            fig, ax = plt.subplots()
            bands = ax.tricontourf(finer, values, levels=10, cmap="viridis")
            ax.tricontour(finer, values, levels=bands.levels, colors="white", linewidths=0.5, alpha=0.6)
            fig.colorbar(bands, ax=ax, label="zinc")''')},
        compare="chart",
        check=("shapes", "colour_bars"),
        choices=("thin triangles at the edge of the points are left out (circle ratio below 0.01, matplotlib "
                 "TriAnalyzer), so the lines do not run along slivers.",
                 "each triangle is cut into 64 (three halvings) with curved values in between (CubicTriInterpolator "
                 "kind \"min_E\", as the gallery's smooth Delaunay example); smoothed=\"geom\" takes kind "
                 "\"geom\".",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ draw_lines_3d
    Entry(
        word="draw_lines_3d",
        option="with_band_between=",
        ours='''
            ring = sdata.table({"x": [1.0, 0.0, -1.0, 2.0, 0.0, -2.0], "y": [0.0, 1.0, 0.0, 0.0, 2.0, 0.0],
                                "z": [0.0, 0.5, 1.0, 0.0, 0.5, 1.0], "edge": ["in"] * 3 + ["out"] * 3})
            chart = sdata.chart(ring)
            chart.draw_lines_3d(x="x", y="y", z="z", colour="edge", with_band_between=True)
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            inner = np.array([[1.0, 0.0, -1.0], [0.0, 1.0, 0.0], [0.0, 0.5, 1.0]])
            outer = np.array([[2.0, 0.0, -2.0], [0.0, 2.0, 0.0], [0.0, 0.5, 1.0]])''', _3D, f'''
            # draw_lines_3d(x="x", y="y", z="z", colour="edge", with_band_between=True)
            ax.fill_between(*inner, *outer, color="{_BLUE}", alpha=0.6)                       # (1)
            ax.plot(*inner, color="{_BLUE}", label="in")
            ax.plot(*outer, color="#E69F00", label="out")
            ax.set(xlabel="x", ylabel="y", zlabel="z")
            ax.legend(title="edge")''')},
        compare="chart",
        check=("faces_3d", "in_3d"),
        choices=("the band between the first group's line and the second's, point by point, in the first group's "
                 "colour and see-through (transparency 0.4 normally), behind the two lines.",),
        also=LOOK,
    ),
    Entry(
        word="draw_lines_3d",
        option="filled_down=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines_3d(x="month_number", y="temperature", z="rain", colour="city", filled_down=True)
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("weather.csv")\n', _3D, f'''
            # draw_lines_3d(x="month_number", y="temperature", z="rain", colour="city", filled_down=True)
            colours = ["{_BLUE}", "#E69F00", "#009E73"]
            for (city, rows), colour in zip(df.groupby("city", sort=False), colours):
                x, y, z = (rows[c].to_numpy(dtype=float) for c in ("month_number", "temperature", "rain"))
                ax.fill_between(x, y, z, x, y, np.zeros(len(z)), color=colour, alpha=0.6)       # (1)
                ax.plot(x, y, z, color=colour, label=city)
            ax.set(xlabel="month_number", ylabel="temperature", zlabel="rain")
            ax.legend(title="city")''')},
        compare="chart",
        check=("faces_3d", "in_3d"),
        choices=("each line filled down to 0 (down_to= another height), in its group's colour and see-through, "
                 "behind the lines.",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ draw_bars_3d
    Entry(
        word="draw_bars_3d",
        option='drawn_as="flat bars"',
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_bars_3d(x="month", y="city", z="rain", drawn_as="flat bars")
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            df = pd.read_csv("weather.csv")
            months, cities = list(pd.unique(df["month"])), list(pd.unique(df["city"]))''', _3D, f'''
            # draw_bars_3d(x="month", y="city", z="rain", drawn_as="flat bars")
            for k, (city, colour) in enumerate(zip(cities, ["{_BLUE}", "#E69F00", "#009E73"])):  # (1)
                rows = df[df["city"] == city]
                places = [months.index(m) for m in rows["month"]]
                ax.bar(places, rows["rain"], zs=k, zdir="y", width=0.8, color=colour, alpha=0.8)
            ax.set_xticks(range(len(months)), labels=months)
            ax.set_yticks(range(len(cities)), labels=cities)
            ax.set(xlabel="month", ylabel="city", zlabel="rain")''')},
        compare="chart",
        check=("shapes", "in_3d"),
        choices=("one flat bar chart for each y, standing at that y, each in its own colour, bars 0.8 of the gap "
                 "between places wide.",),
        also=LOOK,
    ),
    Entry(
        word="draw_bars_3d",
        option="with_bins=",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_bars_3d(x="hours", y="marks", with_bins=5)
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            df = pd.read_csv("marks.csv")
            # draw_bars_3d(x="hours", y="marks", with_bins=5)
            counts, x_edges, y_edges = np.histogram2d(df["hours"], df["marks"], bins=5)        # (1)
            gx, gy = np.meshgrid(x_edges[:-1], y_edges[:-1], indexing="ij")
            width, depth = np.diff(x_edges)[0] * 0.8, np.diff(y_edges)[0] * 0.8''', _3D, f'''
            ax.bar3d(gx.ravel() + width * 0.125, gy.ravel() + depth * 0.125, 0, width, depth, counts.ravel(),
                     color="{_BLUE}", shade=True)
            ax.set(xlabel="hours", ylabel="marks", zlabel="count")''')},
        compare="chart",
        check=("faces_3d", "in_3d"),
        choices=("equal ranges from the smallest to the biggest value of x and of y (NumPy histogram2d), each bar "
                 "0.8 of its square, with a gap round it.",),
        also="Empty squares are drawn as flat bars. " + LOOK,
    ),
    # ------------------------------------------------------------------ look_from, write_note, error bars
    Entry(
        word="look_from",
        option="from_far_away=",
        ours='''
            chart = sdata.chart(sdata.get_example("island"))
            chart.draw_surface(x="east", y="north", z="height")
            chart.look_from(height=20, around=30, from_far_away=True)
        ''',
        compare="none",
        note="matplotlib Axes3D.set_proj_type(\"ortho\") after view_init(elev=20, azim=30): the chart is drawn as "
             "seen from very far away, so lines that are parallel stay parallel. The perspective is a setting of the "
             "drawing that chart_facts does not read; tests/test_mpl_gallery_batches_5_6.py checks it.",
    ),
    Entry(
        word="write_note",
        option="z=",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.write_note("top", x=8, y=150, z=95)
        ''',
        code={"matplotlib": _code(_IMPORT, '            df = pd.read_csv("marks.csv")\n', _3D, f'''
            ax.scatter(df["hours"], df["height"], df["marks"], color="{_BLUE}", depthshade=False)
            # write_note("top", x=8, y=150, z=95)
            ax.text(8, 150, 95, "top", ha="center", va="bottom")
            ax.set(xlabel="hours", ylabel="height", zlabel="marks")''')},
        compare="chart",
        check=("texts", "in_3d"),
        also="On a 3D chart a note needs z=; without it the chart says so instead of guessing a place. " + LOOK,
    ),
    Entry(
        word="draw_error_bars",
        option="column_z=",
        data="marks",
        ours='''
            marks = sdata.get_example("marks")
            marks.add_column("spread", "marks / 20")
            chart = sdata.chart(marks)
            chart.draw_dots_3d(x="hours", y="height", z="marks")
            chart.draw_error_bars(column_z="spread")
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            df = pd.read_csv("marks.csv")
            spread = df["marks"] / 20''', _3D, f'''
            ax.scatter(df["hours"], df["height"], df["marks"], color="{_BLUE}", depthshade=False)
            # draw_error_bars(column_z="spread")
            ax.errorbar(df["hours"], df["height"], df["marks"], zerr=np.vstack([spread, spread]), fmt="none",
                        ecolor="{_BLUE}", capsize=3, elinewidth=1.2)                               # (1)
            ax.set(xlabel="hours", ylabel="height", zlabel="marks")''')},
        compare="chart",
        check=("lines_3d", "in_3d"),
        choices=("the size below and above from your column (two columns: below, above), in the dots' colours, "
                 "with short caps.",),
        also=LOOK,
    ),
    # ------------------------------------------------------------------ specialty charts
    Entry(
        word="draw_polar",
        option='drawn_as="area"',
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_polar(angle="month", distance="rain", colour="city", drawn_as="area")
        ''',
        code={"matplotlib": _code(_IMPORT, f'''
            df = pd.read_csv("weather.csv")
            # draw_polar(angle="month", distance="rain", colour="city", drawn_as="area")
            spoke = {{m: k * 2 * np.pi / df["month"].nunique() for k, m in enumerate(pd.unique(df["month"]))}}  # (1)
            ax = plt.figure().add_subplot(projection="polar")
            ax.set_theta_zero_location("N"), ax.set_theta_direction(-1)                        # (2)
            for (city, rows), colour in zip(df.groupby("city", sort=False), ["{_BLUE}", "#E69F00", "#009E73"]):
                t, r = rows["month"].map(spoke).to_numpy(), rows["rain"].to_numpy(dtype=float)
                t, r = np.r_[t, t[:1]], np.r_[r, r[:1]]                                         # (3)
                ax.plot(t, r, color=colour, linewidth=1.5, label=city)
                ax.fill(t, r, color=colour, alpha=0.25)
            ax.set_xticks(list(spoke.values()), labels=list(spoke))
            ax.legend(title="city", loc="upper left", bbox_to_anchor=(1.05, 1))''')},
        compare="chart",
        check=("lines", "shapes", "polar_start", "legend"),
        choices=("names in angle= get one spoke each, evenly spaced, in the order they first appear in the table.",
                 "with names the chart starts at the top and goes round clockwise, as a radar chart is read.",
                 "each group's points are joined round in order of angle and closed back to the first, then filled "
                 "see-through (transparency 0.75), with the edge drawn solid.",),
        also="Numbers in angle= keep their own angles (degrees, or full_turn=). " + LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option='drawn_as="squares by size"',
        data="island",
        ours='''
            island = sdata.get_example("island")
            island.add_column("change", "height - 30")
            chart = sdata.chart(island)
            chart.draw_heatmap(x="east", y="north", value="change", drawn_as="squares by size")
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            from matplotlib.collections import PatchCollection
            from matplotlib.patches import Rectangle
            df = pd.read_csv("island.csv")
            # draw_heatmap(x="east", y="north", value="height - 30", drawn_as="squares by size")
            values = df.pivot(index="north", columns="east", values="height").to_numpy(dtype=float) - 30
            ends, big = plt.get_cmap("RdBu_r"), np.nanmax(np.abs(values))
            cells = [(i, j, np.sqrt(abs(values[i, j]) / big) * 0.95) for i, j in zip(*np.nonzero(values))]  # (1)
            squares = [Rectangle((j + 0.5 - s / 2, i + 0.5 - s / 2), s, s) for i, j, s in cells]
            colours = [ends(1.0) if values[i, j] > 0 else ends(0.0) for i, j, _ in cells]               # (2)
            fig, ax = plt.subplots()
            ax.add_collection(PatchCollection(squares, facecolors=colours, edgecolors="none"))''')},
        compare="chart",
        check=("shapes", "shape_colours"),
        choices=("each square's area is in proportion to the size of its number (its side to the square root), the "
                 "biggest filling 0.95 of its cell.",
                 "numbers above 0 take the top end of the two-sided colour scale, below 0 the bottom end (dark red "
                 "and dark blue; chart.use_colour_scale(...) changes them); 0 draws nothing.",),
        also="A Hinton diagram. A legend says which colour is above and which below 0. " + LOOK,
    ),
    Entry(
        word="draw_heatmap",
        option="in_rings=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_heatmap(x="month", y="city", value="rain", in_rings=True)
        ''',
        code={"matplotlib": _code(_IMPORT, '''
            from matplotlib.colors import Normalize
            df = pd.read_csv("weather.csv")
            # draw_heatmap(x="month", y="city", value="rain", in_rings=True)
            norm, cities = Normalize(df["rain"].min(), df["rain"].max()), list(pd.unique(df["city"]))
            ax = plt.figure().add_subplot(projection="polar")
            ax.set_theta_zero_location("N"), ax.set_theta_direction(-1)
            for k, city in enumerate(cities):                                                  # (1)
                ring = df[df["city"] == city]
                width = 2 * np.pi / len(ring)                                                  # (2)
                ax.bar(np.arange(len(ring)) * width + width / 2, 1, width=width, bottom=k,
                       color=plt.get_cmap("viridis")(norm(ring["rain"])), edgecolor="white", linewidth=1.0)
            ax.figure.colorbar(plt.cm.ScalarMappable(norm, "viridis"), ax=ax, shrink=0.8, pad=0.1, label="rain")''')},
        compare="chart",
        check=("bars", "polar_start", "colour_bars"),
        choices=("the first y is the ring in the middle, the next ones further out (numbers from small to big, "
                 "words in the order they first appear).",
                 "each ring is cut into as many equal segments as it has x values, starting at the top and going "
                 "round clockwise.",),
        also="A bullseye (as the 17 segments of the heart's left ventricle). " + LOOK,
    ),
    Entry(
        word="draw_dots",
        option="packed_together=",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(size="marks", colour="class", packed_together=True)
        ''',
        compare="none",
        note="A circle for each row, its area in proportion to size= (radius sqrt(size / pi)), drawn as matplotlib "
             "Circle patches with no axes. simplydata places the circles itself, as the gallery's packed-bubble "
             "example does (matplotlib has no packing call): biggest first, each touching one already placed, at "
             "the free place nearest the middle, tried at 36 angles round every placed circle. There is no "
             "library call to compare with; tests/test_mpl_gallery_batches_5_6.py checks the areas and that no "
             "circles overlap.",
    ),
    Entry(
        word="draw_bars",
        option="with_table_under=",
        data="marks",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_bars(x="class", y="marks", colour="subject", with_table_under=True)
        ''',
        code={"seaborn": '''
            import numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("marks.csv")
            fig, ax = plt.subplots()
            sns.barplot(df, x="class", y="marks", hue="subject", errorbar=None, ax=ax)
            # draw_bars(x="class", y="marks", colour="subject", with_table_under=True)
            means = df.pivot_table(index="subject", columns="class", values="marks", aggfunc="mean", sort=False)
            def written(v):                                                                    # (1)
                digits = max(0, min(3, 2 - int(np.floor(np.log10(abs(v))))))
                return str(int(v)) if float(v).is_integer() else f"{v:.{digits}f}".rstrip("0").rstrip(".")
            ax.table(cellText=[[written(v) for v in row] for row in means.to_numpy()],      # (2)
                     rowLabels=list(means.index), colLabels=list(means.columns), loc="bottom", cellLoc="center")
        '''},
        compare="chart",
        check=("tables",),
        choices=("the numbers are written as on a heat map: whole numbers as they are, others to 3 figures at most "
                 "(12.3, 0.123).",
                 "one row for each colour group, one column for each bar's place; the names along x move into the "
                 "table, and the legend goes (the row names say which colour is which).",),
        also=LOOK,
    ),
]
