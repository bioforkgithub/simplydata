"""matplotlib gallery, batches 5 and 6: the new chart words and options read back as data on real, published datasets.

As in cases_underneath_gallery_1_2.py, the simplydata side draws with simplydata words. No simplydata word reads 3D
shapes, arrows, 3D lines or a table inside a chart yet, so both sides read what was drawn with the same chart_facts()
the tests use (the code says so), and each side adds the numbers up the same way (numbers_in: how many numbers, and
their total), so every corner, arrow and cell is compared, not only how many there are. The library side draws the
same chart with matplotlib, NumPy or seaborn itself. R gives the numbers the chart should show where plain base R can
(counts, totals, ranges, averages, slopes by differences).

The datasets are those of the study, read from R's datasets package: Seatbelts (UK drivers killed or seriously
injured, 1969-84), mtcars, Fisher's iris, warpbreaks, airquality and the centres of the 50 US states (state.center).
"""

from __future__ import annotations

import textwrap

FACTS = "from simplydata._underneath.check import chart_facts\n"
LIBRARY = ("import matplotlib.pyplot as plt\nimport numpy as np\nimport pandas as pd\nimport seaborn as sns\n"
           "from simplydata._underneath.check import chart_facts\n")
# every number in a fact (arrays, tuples and lists inside each other; words are left out), and their total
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
THREE_D = """
    fig = plt.figure()
    ax = fig.add_subplot(projection="3d")
"""
FLAT = """
    fig, ax = plt.subplots()
"""
POLAR = """
    fig = plt.figure()
    ax = fig.add_subplot(projection="polar")
"""
BLUE = '"#0072B2"'
# the tops of the flat 3D bars (matplotlib keeps a 3D patch's outline in the private _segment3d)
BAR_TOPS = '"bar tops": float(sum(np.max(np.asarray(p._segment3d)[:, 2]) for p in ax.patches)), "bars": len(ax.patches)'
# the squares in the colour of the top end of the two-sided scale (numbers above 0)
ABOVE = ('"squares above 0": sum(1 for c in f["shape_colours"] '
         'if c[:7] == __import__("matplotlib.colors").colors.to_hex('
         '__import__("matplotlib").colormaps["RdBu_r"](1.0)))')
# the numbers written in a table under the bars, added up (the first row and column are names)
TABLE_TOTAL = '"table total": sum(float(c) for row in f["tables"][0][1:] for c in row[1:])'
# the amount written on each band of a Sankey diagram ("L\n123"), by its name
BANDS = '**{t.split(chr(10))[0]: float(t.split(chr(10))[1]) for t in f["texts"][1]}'
# the sums of the arrows' parts along x and y, which R gives too
PARTS = ('"sum of parts along x": float(np.nansum(f["arrows"][0][2])), '
         '"sum of parts along y": float(np.nansum(f["arrows"][0][3]))')
COLOURS = '["#0072B2", "#E69F00", "#009E73"]'
# the scale of z itself, read on both sides (1 when it is the one asked for)
LOG_Z = '"z on a log scale": float(ax.get_zscale() == "log")'
SYMLOG_Z = '"z on a log scale straight near 0": float(ax.get_zscale() == "symlog")'
ASINH_Z = '"z on an asinh scale": float(ax.get_zscale() == "asinh")'


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def _read(*facts: str, extra: str = "") -> str:
    """A dict: for each fact, how many numbers it holds and their total (numbers_in), and the extra entries."""
    items = [f'"{fact} numbers": numbers_in(f["{fact}"])[0], "{fact} total": numbers_in(f["{fact}"])[1]'
             for fact in facts]
    return "{" + ", ".join(items + ([extra] if extra else [])) + "}"


def _ours(build: str, *facts: str, extra: str = "") -> str:
    """simplydata code: build `chart`, then read the facts no simplydata word reads yet."""
    return _code(FACTS, "import numpy as np", NUMBERS_IN, build, f"""
        # no simplydata word reads {", ".join(facts) or "what this draws"} yet
        fig = chart._render()
        ax = fig.axes[0]
        f = chart_facts(ax)
    """, _read(*facts, extra=extra))


def _library(axes: str, drawing: str, *facts: str, extra: str = "") -> str:
    return _code(LIBRARY, NUMBERS_IN, axes, drawing, "f = chart_facts(ax)", _read(*facts, extra=extra))


def _case(Case, word, title, dataset, ours, parent, label, option="", r="", r_tolerance=1e-9, tolerance=1e-9):
    return Case(word, title, dataset, "real data", ours=ours, parent=parent, parent_label=label,
                parent_tolerance=tolerance, r=r, r_tolerance=r_tolerance, option=option)


# ---------------------------------------------------------------- shared pieces
SB_GRID = """
                wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled", aggfunc="mean")
                gx, gy = np.meshgrid(wide.columns.to_numpy(dtype=float), wide.index.to_numpy(dtype=float))
                gz = wide.to_numpy(dtype=float)
"""
SB_XYZ = 'x="month_of_year", y="year", z="DriversKilled"'
SB_LABELS = 'ax.set(xlabel="month_of_year", ylabel="year", zlabel="DriversKilled")'


def _three_d_cases(Case):
    return [
        _case(Case, "draw_contour_3d", "Seatbelts: drivers killed by month and year, filled level bands standing in "
              "3D", "Seatbelts",
              _ours(f"chart = sdata.chart(data).draw_contour_3d({SB_XYZ})", "shapes", "in_3d", "colour_bars"),
              _library(THREE_D, SB_GRID + f"""
                bands = ax.contourf(gx, gy, gz, levels=10, cmap="viridis")
                {SB_LABELS}
                fig.colorbar(bands, ax=ax, shrink=0.6, pad=0.1, label="DriversKilled")
              """, "shapes", "in_3d", "colour_bars"), "matplotlib Axes3D.contourf (10 levels) + Figure.colorbar"),
        _case(Case, "draw_contour_3d", "Seatbelts: the level lines of drivers killed pulled out into ribbons",
              "Seatbelts",
              _ours(f'chart = sdata.chart(data).draw_contour_3d({SB_XYZ}, filled=False, drawn_as="ribbons")',
                    "faces_3d", "in_3d"),
              _library(THREE_D, SB_GRID + f"""
                lines = ax.contour(gx, gy, gz, levels=10, cmap="viridis", extend3d=True)
                {SB_LABELS}
                fig.colorbar(lines, ax=ax, shrink=0.6, pad=0.1, label="DriversKilled")
              """, "faces_3d", "in_3d"), "matplotlib Axes3D.contour(extend3d=True)", option='drawn_as="ribbons"'),
        _case(Case, "draw_sticks_3d", "mtcars: a stick up to each car's fuel use, over its weight and horsepower",
              "mtcars", _ours('chart = sdata.chart(data).draw_sticks_3d(x="wt", y="hp", z="mpg")', "lines_3d",
                              "in_3d"),
              _library(THREE_D, f"""
                sticks = ax.stem(data["wt"], data["hp"], data["mpg"], linefmt="-", markerfmt="o", basefmt=" ")
                sticks.markerline.set_color({BLUE})
                sticks.stemlines.set_color({BLUE})
                ax.set(xlabel="wt", ylabel="hp", zlabel="mpg")
              """, "lines_3d", "in_3d"), "matplotlib Axes3D.stem",
              ),
        _case(Case, "draw_cubes_3d", "Seatbelts: a cube for each month at the level of drivers killed (in 25s)",
              "Seatbelts", _ours(_code("""
                table = sdata.table(data)
                table.add_column("level", "DriversKilled // 25")
                chart = sdata.chart(table).draw_cubes_3d(x="month_of_year", y="year", z="level")
              """), "faces_3d", "in_3d"),
              _library(THREE_D, f"""
                places = np.column_stack([data["month_of_year"], data["year"], data["DriversKilled"] // 25])
                places = places.astype(int)
                low = places.min(axis=0)
                filled = np.zeros(tuple(places.max(axis=0) - low + 1), dtype=bool)
                filled[tuple((places - low).T)] = True
                corners = [c + k - 0.5 for c, k in zip(np.indices(np.array(filled.shape) + 1), low)]
                ax.voxels(*corners, filled, facecolors={BLUE}, edgecolors="#00446b", linewidth=0.3)
                ax.set(xlabel="month_of_year", ylabel="year", zlabel="level")
              """, "faces_3d", "in_3d"), "NumPy (a grid of yes/no) + matplotlib Axes3D.voxels",
              ),
        _case(Case, "use_log_scale_z", "mtcars: fuel use, weight and horsepower, horsepower on a log scale",
              "mtcars", _ours(_code("""
                chart = sdata.chart(data).draw_dots_3d(x="wt", y="mpg", z="hp")
                chart.use_log_scale_z()
              """), "in_3d", extra=LOG_Z),
              _library(THREE_D, f"""
                ax.set_zscale("log")
                ax.scatter(data["wt"], data["mpg"], data["hp"], color={BLUE}, depthshade=False)
                ax.set(xlabel="wt", ylabel="mpg", zlabel="hp")
              """, "in_3d", extra=LOG_Z), "matplotlib Axes3D.set_zscale(\"log\") + scatter"),
        _case(Case, "use_log_scale_z", "Seatbelts: rear-seat casualties on a log scale that is straight near 0",
              "Seatbelts", _ours(_code("""
                chart = sdata.chart(data).draw_dots_3d(x="month_of_year", y="year", z="rear")
                chart.use_log_scale_z(through_zero=True)
              """), "in_3d", extra=SYMLOG_Z),
              _library(THREE_D, f"""
                ax.set_zscale("symlog")
                ax.scatter(data["month_of_year"], data["year"], data["rear"], color={BLUE}, depthshade=False)
                ax.set(xlabel="month_of_year", ylabel="year", zlabel="rear")
              """, "in_3d", extra=SYMLOG_Z), "matplotlib Axes3D.set_zscale(\"symlog\") + scatter", option="through_zero="),
        _case(Case, "use_scale_z", "Seatbelts: rear-seat casualties on an asinh scale",
              "Seatbelts", _ours(_code("""
                chart = sdata.chart(data).draw_dots_3d(x="month_of_year", y="year", z="rear")
                chart.use_scale_z("asinh")
              """), "in_3d", extra=ASINH_Z),
              _library(THREE_D, f"""
                ax.scatter(data["month_of_year"], data["year"], data["rear"], color={BLUE}, depthshade=False)
                ax.set(xlabel="month_of_year", ylabel="year", zlabel="rear")
                ax.set_zscale("asinh")
              """, "in_3d", extra=ASINH_Z), "matplotlib scatter + Axes3D.set_zscale(\"asinh\")"),
        _case(Case, "draw_surface", "Seatbelts: drivers killed as a surface in one colour", "Seatbelts",
              _ours(f'chart = sdata.chart(data).draw_surface({SB_XYZ}, colour="steelblue")', "faces_3d", "in_3d"),
              _library(THREE_D, SB_GRID + f"""
                ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, color="steelblue")
                {SB_LABELS}
              """, "faces_3d", "in_3d"), "matplotlib Axes3D.plot_surface(color=)", option="colour="),
        _case(Case, "draw_surface", "Seatbelts: drivers killed as a surface, filled level bands on the floor and "
              "walls", "Seatbelts",
              _ours(f'chart = sdata.chart(data).draw_surface({SB_XYZ}, with_height_bands="floor and walls")',
                    "shapes", "in_3d", "colour_bars"),
              _library(THREE_D, SB_GRID + f"""
                kw = dict(cmap="viridis", vmin=np.nanmin(gz), vmax=np.nanmax(gz))
                surface = ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, **kw)
                for way, at in (("z", gz.min()), ("x", gx.min()), ("y", gy.max())):
                    ax.contourf(gx, gy, gz, zdir=way, offset=at, levels=10, **kw)
                ax.set(xlim=(gx.min(), gx.max()), ylim=(gy.min(), gy.max()))
                {SB_LABELS}
                fig.colorbar(surface, ax=ax, shrink=0.6, pad=0.1, label="DriversKilled")
              """, "shapes", "in_3d", "colour_bars"), "matplotlib plot_surface + contourf(zdir=, offset=) x 3",
              option="with_height_bands="),
        _case(Case, "draw_surface", "Seatbelts: drivers killed as a surface, level lines on the floor and walls",
              "Seatbelts",
              _ours(f'chart = sdata.chart(data).draw_surface({SB_XYZ}, with_height_lines="floor and walls")',
                    "shapes", "in_3d"),
              _library(THREE_D, SB_GRID + f"""
                kw = dict(cmap="viridis", vmin=np.nanmin(gz), vmax=np.nanmax(gz))
                surface = ax.plot_surface(gx, gy, gz, linewidth=0, antialiased=True, **kw)
                for way, at in (("z", gz.min()), ("x", gx.min()), ("y", gy.max())):
                    ax.contour(gx, gy, gz, zdir=way, offset=at, levels=10, **kw)
                ax.set(xlim=(gx.min(), gx.max()), ylim=(gy.min(), gy.max()))
                {SB_LABELS}
                fig.colorbar(surface, ax=ax, shrink=0.6, pad=0.1, label="DriversKilled")
              """, "shapes", "in_3d"), "matplotlib plot_surface + contour(zdir=, offset=) x 3",
              option='with_height_lines="floor and walls"'),
        _case(Case, "draw_surface", "mtcars: fuel use over weight and quarter-mile time, triangles from two other "
              "columns (horsepower and displacement)", "mtcars",
              _ours('chart = sdata.chart(data).draw_surface(x="wt", y="qsec", z="mpg", triangles_from=["hp", "disp"])',
                    "in_3d"),
              _library(THREE_D, """
                from matplotlib.tri import Triangulation
                mesh = Triangulation(data["hp"], data["disp"])
                ax.plot_trisurf(data["wt"], data["qsec"], data["mpg"], triangles=mesh.triangles, cmap="viridis",
                                vmin=data["mpg"].min(), vmax=data["mpg"].max(), linewidth=0.2, antialiased=True)
                ax.set(xlabel="wt", ylabel="qsec", zlabel="mpg")
              """, "in_3d"), "matplotlib Triangulation(hp, disp) + plot_trisurf(triangles=)",
              option="triangles_from="),
        _case(Case, "draw_surface", "Seatbelts: drivers killed as wires along the months only", "Seatbelts",
              _ours(f'chart = sdata.chart(data).draw_surface({SB_XYZ}, as_wires="along x")', "lines_3d", "in_3d"),
              _library(THREE_D, SB_GRID + f"""
                ax.plot_wireframe(gx, gy, gz, color={BLUE}, linewidth=0.8, rcount=50, ccount=0)
                {SB_LABELS}
              """, "lines_3d", "in_3d"), "matplotlib plot_wireframe(ccount=0)", option='as_wires="along x"'),
        _case(Case, "draw_lines_3d", "Student's sleep data: the extra sleep of the 10 patients with each drug, a "
              "band between the two drugs", "Student's sleep data",
              _ours('chart = sdata.chart(data).draw_lines_3d(x="ID", y="ID", z="extra", colour="group", '
                    'with_band_between=True)', "faces_3d", "in_3d"),
              _library(THREE_D, f"""
                one, two = (data[data["group"] == g] for g in pd.unique(data["group"]))
                first = [one[c].to_numpy(dtype=float) for c in ("ID", "ID", "extra")]
                second = [two[c].to_numpy(dtype=float) for c in ("ID", "ID", "extra")]
                ax.fill_between(*first, *second, color={BLUE}, alpha=0.6)
                ax.plot(*first, color={BLUE})
                ax.plot(*second, color="#E69F00")
                ax.set(xlabel="ID", ylabel="ID", zlabel="extra")
              """, "faces_3d", "in_3d"), "matplotlib Axes3D.fill_between(x1, y1, z1, x2, y2, z2)",
              option="with_band_between="),
        _case(Case, "draw_lines_3d", "Seatbelts: drivers killed in 1982 to 1984, each year a curve filled down to 0",
              "Seatbelts", _ours(_code("""
                table = sdata.table(data)
                table.keep_rows_where("year", is_at_least=1982)
                chart = sdata.chart(table).draw_lines_3d(x="month_of_year", y="year", z="DriversKilled",
                                                         colour="year", filled_down=True)
              """), "faces_3d", "in_3d"),
              _library(THREE_D, f"""
                part = data[data["year"] >= 1982]
                for (year, rows), colour in zip(part.groupby("year", sort=True), {COLOURS}):
                    x, y, z = (rows[c].to_numpy(dtype=float) for c in ("month_of_year", "year", "DriversKilled"))
                    ax.fill_between(x, y, z, x, y, np.zeros(len(z)), color=colour, alpha=0.6)
                    ax.plot(x, y, z, color=colour, label=str(year))
                ax.set(xlabel="month_of_year", ylabel="year", zlabel="DriversKilled")
              """, "faces_3d", "in_3d"), "matplotlib Axes3D.fill_between(x, y, z, x, y, 0) for each year",
              option="filled_down="),
        _case(Case, "draw_bars_3d", "warpbreaks: average breaks for each wool and tension, a flat bar chart for each "
              "wool", "warpbreaks", _ours(_code("""
                table = sdata.table(data).find_average_of("breaks", for_each_group_in=["tension", "wool"])
                chart = sdata.chart(table).draw_bars_3d(x="tension", y="wool", z="breaks",
                                                        drawn_as="flat bars")
              """), "in_3d", extra=BAR_TOPS),
              _library(THREE_D, f"""
                means = data.groupby(["tension", "wool"])["breaks"].mean().reset_index()  # as find_average_of
                tensions, wools = list(pd.unique(means["tension"])), list(pd.unique(means["wool"]))
                for k, (wool, colour) in enumerate(zip(wools, {COLOURS})):
                    rows = means[means["wool"] == wool]
                    places = [tensions.index(t) for t in rows["tension"]]
                    ax.bar(places, rows["breaks"], zs=k, zdir="y", width=0.8, color=colour, alpha=0.8)
                ax.set_xticks(range(len(tensions)), labels=tensions)
                ax.set_yticks(range(len(wools)), labels=wools)
                ax.set(xlabel="tension", ylabel="wool", zlabel="average of breaks")
              """, "in_3d", extra=BAR_TOPS),
              "pandas groupby mean + matplotlib Axes3D.bar(zs=, zdir=\"y\") for each wool",
              option='drawn_as="flat bars"',
              r="list(`bar tops` = sum(tapply(breaks, list(wool, tension), mean)), bars = 6)"),
        _case(Case, "draw_bars_3d", "iris: how many flowers have each sepal length and width (6 ranges each), as 3D "
              "bars", "iris",
              _ours('chart = sdata.chart(data).draw_bars_3d(x="Sepal.Length", y="Sepal.Width", with_bins=6)',
                    "faces_3d", "in_3d"),
              _library(THREE_D, f"""
                counts, x_edges, y_edges = np.histogram2d(data["Sepal.Length"], data["Sepal.Width"], bins=6)
                gx, gy = np.meshgrid(x_edges[:-1], y_edges[:-1], indexing="ij")
                width, depth = np.diff(x_edges)[0] * 0.8, np.diff(y_edges)[0] * 0.8
                ax.bar3d(gx.ravel() + width * 0.125, gy.ravel() + depth * 0.125, 0, width, depth, counts.ravel(),
                         color={BLUE}, shade=True)
                ax.set(xlabel="Sepal.Length", ylabel="Sepal.Width", zlabel="count")
              """, "faces_3d", "in_3d"), "NumPy histogram2d + matplotlib Axes3D.bar3d", option="with_bins="),
        _case(Case, "write_note", "mtcars: a note at the lightest car in a 3D chart of weight, horsepower and fuel "
              "use", "mtcars", _ours(_code("""
                chart = sdata.chart(data).draw_dots_3d(x="wt", y="hp", z="mpg")
                chart.write_note("lightest", x=1.513, y=113, z=30.4)
              """), "in_3d", extra='"notes": len(f["texts"][1])'),
              _library(THREE_D, f"""
                ax.scatter(data["wt"], data["hp"], data["mpg"], color={BLUE}, depthshade=False)
                light = data.loc[data["wt"].idxmin()]
                ax.text(light["wt"], light["hp"], light["mpg"], "lightest", ha="center", va="bottom")
                ax.set(xlabel="wt", ylabel="hp", zlabel="mpg")
              """, "in_3d", extra='"notes": len(f["texts"][1])'), "matplotlib Axes3D.text(x, y, z, s)",
              option="z="),
        _case(Case, "draw_error_bars", "mtcars: fuel use by weight and horsepower, with a tenth of it as an error up "
              "and down", "mtcars", _ours(_code("""
                table = sdata.table(data)
                table.add_column("spread", "mpg / 10")
                chart = sdata.chart(table).draw_dots_3d(x="wt", y="hp", z="mpg")
                chart.draw_error_bars(column_z="spread")
              """), "lines_3d", "in_3d"),
              _library(THREE_D, f"""
                spread = data["mpg"] / 10
                ax.scatter(data["wt"], data["hp"], data["mpg"], color={BLUE}, depthshade=False)
                ax.errorbar(data["wt"], data["hp"], data["mpg"], zerr=np.vstack([spread, spread]), fmt="none",
                            ecolor={BLUE}, capsize=3, elinewidth=1.2)
                ax.set(xlabel="wt", ylabel="hp", zlabel="mpg")
              """, "lines_3d", "in_3d"), "matplotlib Axes3D.errorbar(zerr=)", option="column_z="),
    ]


def _flow_cases(Case):
    slope = """
                wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled", aggfunc="mean")
                gx, gy = np.meshgrid(wide.columns.to_numpy(dtype=float), wide.index.to_numpy(dtype=float))
                up_y, up_x = np.gradient(wide.to_numpy(dtype=float), wide.index.to_numpy(dtype=float),
                                         wide.columns.to_numpy(dtype=float))
    """
    sb_slope = 'chart = sdata.chart(data).draw_flow_arrows(x="month_of_year", y="year", slope_of="DriversKilled"'
    aq = ('chart = sdata.chart(data).draw_flow_arrows(x="Temp", y="Ozone", direction="Solar.R", speed="Wind"')
    aq_parts = """
                rows = data.dropna(subset=["Temp", "Ozone", "Solar.R", "Wind"])
                way = np.deg2rad(rows["Solar.R"])
                u, v = rows["Wind"] * np.sin(way), rows["Wind"] * np.cos(way)
    """
    return [
        _case(Case, "draw_flow_arrows", "Seatbelts: arrows up the slope of drivers killed over months and years",
              "Seatbelts", _ours(sb_slope + ")", "arrows", extra=PARTS),
              _library(FLAT, slope + f"""
                ax.quiver(gx.ravel(), gy.ravel(), up_x.ravel(), up_y.ravel(), color={BLUE})
                ax.set(xlabel="month_of_year", ylabel="year")
              """, "arrows", extra=PARTS), "NumPy gradient + matplotlib quiver",
              r="""
                z <- matrix(DriversKilled[order(year, month_of_year)], nrow = 12)  # months down, years across
                dx <- rbind(z[2, ] - z[1, ], (z[3:12, ] - z[1:10, ]) / 2, z[12, ] - z[11, ])
                dy <- cbind(z[, 2] - z[, 1], (z[, 3:16] - z[, 1:14]) / 2, z[, 16] - z[, 15])
                list(`sum of parts along x` = sum(dx), `sum of parts along y` = sum(dy))
              """, r_tolerance=1e-9),
        _case(Case, "draw_flow_arrows", "iris: an arrow at each flower's sepal, made of its petal length and width",
              "iris", _ours('chart = sdata.chart(data).draw_flow_arrows(x="Sepal.Length", y="Sepal.Width", '
                            'part_x="Petal.Length", part_y="Petal.Width")', "arrows", extra=PARTS),
              _library(FLAT, f"""
                ax.quiver(data["Sepal.Length"], data["Sepal.Width"], data["Petal.Length"], data["Petal.Width"],
                          color={BLUE})
                ax.set(xlabel="Sepal.Length", ylabel="Sepal.Width")
              """, "arrows", extra=PARTS), "matplotlib quiver(X, Y, U, V)", option="part_x=",
              r="list(`sum of parts along x` = sum(Petal.Length), `sum of parts along y` = sum(Petal.Width))"),
        _case(Case, "draw_flow_arrows", "airquality: wind speed as arrows turned by the solar radiation (as compass "
              "degrees), over temperature and ozone", "airquality (R datasets)", _ours(aq + ")", "arrows", extra=PARTS),
              _library(FLAT, aq_parts + f"""
                ax.quiver(rows["Temp"], rows["Ozone"], u, v, color={BLUE})
                ax.set(xlabel="Temp", ylabel="Ozone")
              """, "arrows", extra=PARTS), "NumPy sin and cos of the compass degrees + matplotlib quiver",
              option="direction=",
              r="""
                ok <- complete.cases(Temp, Ozone, Solar.R, Wind)
                a <- Solar.R[ok] * pi / 180
                list(`sum of parts along x` = sum(Wind[ok] * sin(a)), `sum of parts along y` = sum(Wind[ok] * cos(a)))
              """, r_tolerance=1e-9),
        _case(Case, "draw_flow_arrows", "airquality: the same wind as weather-map wind barbs",
              "airquality (R datasets)", _ours(aq + ', drawn_as="wind barbs")', "arrows"),
              _library(FLAT, aq_parts + f"""
                ax.barbs(rows["Temp"], rows["Ozone"], u, v, color={BLUE})
                ax.set(xlabel="Temp", ylabel="Ozone")
              """, "arrows"), "matplotlib barbs(X, Y, U, V)", option='drawn_as="wind barbs"'),
        _case(Case, "draw_flow_arrows", "Seatbelts: lines that follow the slope of drivers killed", "Seatbelts",
              _ours(sb_slope + ', drawn_as="flow lines")', "segments"),
              _library(FLAT, slope + f"""
                ax.streamplot(gx, gy, up_x, up_y, color={BLUE}, density=1.2, linewidth=1.0)
                ax.set(xlabel="month_of_year", ylabel="year")
              """, "segments"), "NumPy gradient + matplotlib streamplot", option='drawn_as="flow lines"'),
        _case(Case, "draw_flow_arrows", "airquality: the wind arrows with a key arrow of 10 mph",
              "airquality (R datasets)", _ours(aq + ', legend_arrow=10, unit="mph")', "arrows",
                                               extra='"key": f["arrows"][-1][1]'),
              _library(FLAT, aq_parts + f"""
                arrows = ax.quiver(rows["Temp"], rows["Ozone"], u, v, color={BLUE})
                ax.quiverkey(arrows, 0.80, 0.04, 10, "10 mph", labelpos="E", coordinates="axes")
                ax.set(xlabel="Temp", ylabel="Ozone")
              """, "arrows", extra='"key": f["arrows"][-1][1]'), "matplotlib quiver + quiverkey",
              option="legend_arrow="),
        _case(Case, "draw_flow_arrows", "iris: the petal arrows at their true length in the units of the axes",
              "iris", _ours('chart = sdata.chart(data).draw_flow_arrows(x="Sepal.Length", y="Sepal.Width", '
                            'part_x="Petal.Length", part_y="Petal.Width", at_true_length=True)', "arrows",
                            extra='"in the units of the axes": float(f["arrows"][0][5] == "xy")'),
              _library(FLAT, f"""
                ax.quiver(data["Sepal.Length"], data["Sepal.Width"], data["Petal.Length"], data["Petal.Width"],
                          color={BLUE}, angles="xy", scale_units="xy", scale=1)
                ax.set(xlabel="Sepal.Length", ylabel="Sepal.Width")
              """, "arrows", extra='"in the units of the axes": float(f["arrows"][0][5] == "xy")'),
              "matplotlib quiver(angles=\"xy\", scale_units=\"xy\", scale=1)", option="at_true_length="),
        _case(Case, "draw_flow_arrows_3d", "iris: 3D arrows at each flower's sepal and petal length, made of its "
              "widths", "iris",
              _ours('chart = sdata.chart(data).draw_flow_arrows_3d(x="Sepal.Length", y="Petal.Length", z="Sepal.Width",'
                    ' part_x="Petal.Width", part_y="Sepal.Width", part_z="Petal.Width")', "lines_3d", "in_3d"),
              _library(THREE_D, f"""
                ax.quiver(data["Sepal.Length"], data["Petal.Length"], data["Sepal.Width"], data["Petal.Width"],
                          data["Sepal.Width"], data["Petal.Width"], color={BLUE}, arrow_length_ratio=0.3)
                ax.set(xlabel="Sepal.Length", ylabel="Petal.Length", zlabel="Sepal.Width")
              """, "lines_3d", "in_3d"), "matplotlib Axes3D.quiver(x, y, z, u, v, w)"),
    ]


def _mesh_cases(Case):
    centres = 'chart = sdata.chart(data).draw_triangles_between_points(x="lon", y="lat"'
    return [
        _case(Case, "draw_triangles_between_points", "state.center: the triangles that join the centres of the 50 "
              "US states", "state.center (R datasets)", _ours(centres + ")", "lines"),
              _library(FLAT, f"""
                from matplotlib.tri import Triangulation
                ax.triplot(Triangulation(data["lon"], data["lat"]), color={BLUE}, linewidth=1.0, marker="o",
                           markersize=3)
                ax.set(xlabel="lon", ylabel="lat")
              """, "lines"), "matplotlib Triangulation (Delaunay) + triplot"),
        _case(Case, "draw_triangles_between_points", "state.center: the triangles of the table word, drawn",
              "state.center (R datasets)", _ours(_code("""
                states = sdata.table(data)
                triangles = states.find_triangles_between_points(x="lon", y="lat")
                chart = sdata.chart(states).draw_triangles_between_points(x="lon", y="lat", triangles_from=triangles)
              """), "lines"),
              _library(FLAT, f"""
                from matplotlib.tri import Triangulation
                from scipy.spatial import Delaunay
                corners = Delaunay(data[["lon", "lat"]].to_numpy(dtype=float)).simplices
                ax.triplot(Triangulation(data["lon"], data["lat"], triangles=corners), color={BLUE}, linewidth=1.0,
                           marker="o", markersize=3)
                ax.set(xlabel="lon", ylabel="lat")
              """, "lines"), "SciPy spatial.Delaunay + matplotlib Triangulation(triangles=) + triplot",
              option="triangles_from="),
        _case(Case, "draw_triangles_between_points", "state.center: each triangle coloured by the latitude of its "
              "corners", "state.center (R datasets)", _ours(centres + ', colour="lat")', "shapes", "colour_bars"),
              _library(FLAT, """
                from matplotlib.tri import Triangulation
                mesh = Triangulation(data["lon"], data["lat"])
                cells = ax.tripcolor(mesh, data["lat"], shading="flat", cmap="viridis", vmin=data["lat"].min(),
                                     vmax=data["lat"].max())
                ax.triplot(mesh, color="black", linewidth=0.4, alpha=0.5)
                fig.colorbar(cells, ax=ax, label="lat")
                ax.set(xlabel="lon", ylabel="lat")
              """, "shapes", "colour_bars"), "matplotlib tripcolor(shading=\"flat\") + triplot", option="colour="),
        _case(Case, "draw_contour", "iris: smooth level lines of petal length over the scattered sepal lengths and "
              "widths", "iris",
              _ours('chart = sdata.chart(data).draw_contour(x="Sepal.Length", y="Sepal.Width", z="Petal.Length", '
                    'smoothed=True)', "shapes", "colour_bars"),
              _library(FLAT, """
                from matplotlib.tri import CubicTriInterpolator, TriAnalyzer, Triangulation, UniformTriRefiner
                points = data.groupby(["Sepal.Length", "Sepal.Width"], sort=False)["Petal.Length"].mean().reset_index()
                mesh = Triangulation(points["Sepal.Length"], points["Sepal.Width"])
                values = points["Petal.Length"].to_numpy(dtype=float, copy=True)  # matplotlib changes it
                mesh.set_mask(TriAnalyzer(mesh).get_flat_tri_mask(min_circle_ratio=0.01))
                finer, smooth = UniformTriRefiner(mesh).refine_field(
                    values, subdiv=3, triinterpolator=CubicTriInterpolator(mesh, values, kind="min_E"))
                bands = ax.tricontourf(finer, smooth, levels=10, cmap="viridis")
                ax.tricontour(finer, smooth, levels=bands.levels, colors="white", linewidths=0.5, alpha=0.6)
                fig.colorbar(bands, ax=ax, label="Petal.Length")
              """, "shapes", "colour_bars"),
              "pandas groupby mean (one value per place) + matplotlib TriAnalyzer + UniformTriRefiner"
              "(CubicTriInterpolator) + tricontourf", option="smoothed="),
    ]


def _special_cases(Case):
    return [
        _case(Case, "draw_flow_bands", "warpbreaks: the breaks of wool A split by tension (a Sankey diagram; the 9 "
              "rows of each tension added up)", "warpbreaks", _ours(_code("""
                table = sdata.table(data)
                table.keep_rows_where("wool", is_equal_to="A")
                chart = sdata.chart(table).draw_flow_bands(links_from="wool", links_to="tension", strength="breaks")
              """), "shapes", extra=BANDS),
              _library(FLAT, f"""
                from matplotlib.sankey import Sankey
                parts = data[data["wool"] == "A"].groupby("tension", sort=False)["breaks"].sum()
                sankey = Sankey(ax=ax, scale=1 / parts.sum(), unit="", format="%G", gap=0.25, offset=0.15)
                sankey.add(flows=[parts.sum()] + list(-parts), labels=["A"] + list(parts.index),
                           orientations=[0, 0, 1, -1], facecolor={BLUE}, edgecolor={BLUE}, alpha=0.8)
                sankey.finish()
              """, "shapes", extra=BANDS),
              "pandas groupby sums + matplotlib Sankey(scale=1 / total).add(flows=, labels=, orientations=)",
              r="list(A = sum(breaks[wool == 'A']), L = sum(breaks[wool == 'A' & tension == 'L']), "
                "M = sum(breaks[wool == 'A' & tension == 'M']), H = sum(breaks[wool == 'A' & tension == 'H']))",
              r_tolerance=0),
        _case(Case, "draw_polar", "warpbreaks: average breaks for each tension as a radar chart, one shape per wool",
              "warpbreaks", _ours(_code("""
                table = sdata.table(data).find_average_of("breaks", for_each_group_in=["wool", "tension"])
                chart = sdata.chart(table).draw_polar(angle="tension", distance="breaks", colour="wool",
                                                      drawn_as="area")
              """), "lines", "shapes", "polar_start"),
              _library(POLAR, f"""
                means = data.groupby(["wool", "tension"])["breaks"].mean().reset_index()  # as find_average_of
                tensions = list(pd.unique(means["tension"]))
                spoke = {{t: k * 2 * np.pi / len(tensions) for k, t in enumerate(tensions)}}
                ax.set_theta_zero_location("N")
                ax.set_theta_direction(-1)
                for (wool, rows), colour in zip(means.groupby("wool", sort=False), {COLOURS}):
                    t, r = rows["tension"].map(spoke).to_numpy(), rows["breaks"].to_numpy(dtype=float)
                    order = np.argsort(t, kind="stable")
                    t, r = np.r_[t[order], t[order][:1]], np.r_[r[order], r[order][:1]]
                    ax.plot(t, r, color=colour, linewidth=1.5, label=wool)
                    ax.fill(t, r, color=colour, alpha=0.25)
                ax.set_xticks(list(spoke.values()), labels=tensions)
              """, "lines", "shapes", "polar_start"), "pandas groupby mean + matplotlib plot and fill on polar axes",
              option='drawn_as="area"'),
        _case(Case, "draw_heatmap", "Seatbelts: drivers killed each month above or below 125, as squares by size "
              "(a Hinton diagram)", "Seatbelts", _ours(_code("""
                table = sdata.table(data)
                table.add_column("change", "DriversKilled - 125")
                chart = sdata.chart(table).draw_heatmap(x="month_of_year", y="year", value="change",
                                                        drawn_as="squares by size")
              """), "shapes", extra='"squares": len(f["shapes"]), ' + ABOVE),
              _library(FLAT, """
                from matplotlib.collections import PatchCollection
                from matplotlib.patches import Rectangle
                wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled", aggfunc="mean")
                values = wide.to_numpy(dtype=float) - 125
                ends, big = plt.get_cmap("RdBu_r"), np.nanmax(np.abs(values))
                cells = [(i, j, np.sqrt(abs(values[i, j]) / big) * 0.95) for i, j in zip(*np.nonzero(values))]
                squares = [Rectangle((j + 0.5 - s / 2, i + 0.5 - s / 2), s, s) for i, j, s in cells]
                colours = [ends(1.0) if values[i, j] > 0 else ends(0.0) for i, j, _ in cells]
                ax.add_collection(PatchCollection(squares, facecolors=colours, edgecolors="none"))
              """, "shapes", extra='"squares": len(f["shapes"]), ' + ABOVE),
              "pandas pivot_table + matplotlib Rectangle patches",
              option='drawn_as="squares by size"',
              r="list(squares = sum(DriversKilled != 125), `squares above 0` = sum(DriversKilled > 125))",
              r_tolerance=0),
        _case(Case, "draw_heatmap", "Seatbelts: drivers killed in 1982 to 1984 as rings of 12 months (a bullseye)",
              "Seatbelts", _ours(_code("""
                table = sdata.table(data)
                table.keep_rows_where("year", is_at_least=1982)
                chart = sdata.chart(table).draw_heatmap(x="month_of_year", y="year", value="DriversKilled",
                                                        in_rings=True)
              """), "bars", "colour_bars"),
              _library(POLAR, """
                from matplotlib.colors import Normalize
                part = data[data["year"] >= 1982]
                norm = Normalize(part["DriversKilled"].min(), part["DriversKilled"].max())
                ax.set_theta_zero_location("N")
                ax.set_theta_direction(-1)
                for k, (year, ring) in enumerate(part.groupby("year", sort=True)):
                    ring = ring.sort_values("month_of_year")
                    width = 2 * np.pi / len(ring)
                    ax.bar(np.arange(len(ring)) * width + width / 2, 1, width=width, bottom=k,
                           color=plt.get_cmap("viridis")(norm(ring["DriversKilled"])), edgecolor="white")
                fig.colorbar(plt.cm.ScalarMappable(norm, "viridis"), ax=ax, shrink=0.8, pad=0.1, label="DriversKilled")
              """, "bars", "colour_bars"), "matplotlib Axes.bar(width=, bottom=) on polar axes", option="in_rings="),
        _case(Case, "draw_bars", "warpbreaks: average breaks for each tension and wool, with the numbers in a table "
              "under the bars", "warpbreaks",
              _ours('chart = sdata.chart(data).draw_bars(x="tension", y="breaks", colour="wool", '
                    'with_table_under=True)', extra=TABLE_TOTAL),
              _library(FLAT, """
                sns.barplot(data, x="tension", y="breaks", hue="wool", errorbar=None, ax=ax)
                means = data.pivot_table(index="wool", columns="tension", values="breaks", aggfunc="mean",
                                         sort=False)
                def written(v):
                    digits = max(0, min(3, 2 - int(np.floor(np.log10(abs(v))))))
                    return str(int(v)) if float(v).is_integer() else f"{v:.{digits}f}".rstrip("0").rstrip(".")
                ax.table(cellText=[[written(v) for v in row] for row in means.to_numpy()], rowLabels=list(means.index),
                         colLabels=list(means.columns), loc="bottom", cellLoc="center")
              """, extra=TABLE_TOTAL),
              "seaborn barplot + pandas pivot_table means + matplotlib Axes.table", option="with_table_under=",
              r="list(`table total` = sum(round(tapply(breaks, list(wool, tension), mean), 1)))",
              r_tolerance=1e-9),
    ]


def cases(Case):
    return _three_d_cases(Case) + _flow_cases(Case) + _mesh_cases(Case) + _special_cases(Case)
