"""matplotlib gallery, batches 1 and 2: the new chart words and options read back as data on real, published datasets.

As in cases_underneath_charts_2.py, the simplydata side reads what its own chart drew with the simplydata read-back
words (chart.get_numbers_drawn(), chart.get_text_drawn(), table.as_list()) and table words. The colour of each cell
is read back as its colour code, and the codes are added up as their red, green and blue parts, so the colours of
every cell are compared, not only the numbers behind them. What no simplydata word reads yet (a colour bar, the scale
of a colour map, the light on a picture, the marks at the end of an error bar, a small chart inside a chart) is read
with the same chart_facts() and matplotlib getters the tests use, and the code says so. The library side draws the
same chart with matplotlib, seaborn, NumPy or SciPy and reads it the same way; R gives the numbers the chart should
show (averages, counts, ranges), where it is plain base R.

The datasets are those of the study, read from R's datasets package: Seatbelts (UK drivers killed or seriously
injured, 1969-84), mtcars, warpbreaks, Lake Huron, Fisher's iris and airquality.
"""

from __future__ import annotations

import textwrap

FACTS = "from simplydata._underneath.check import chart_facts\n"
LIBRARY = ("import matplotlib.pyplot as plt\nimport numpy as np\nimport seaborn as sns\n"
           "from matplotlib.colors import to_hex\nfrom simplydata._underneath.check import chart_facts\n")
# the colour codes of the cells, added up: the same on both sides only when every cell has the same colour
TOTALS = """
    def colour_totals(codes):
        filled = [c for c in codes if c]
        return {"cells": len(codes), "red total": sum(int(c[1:3], 16) for c in filled),
                "green total": sum(int(c[3:5], 16) for c in filled),
                "blue total": sum(int(c[5:7], 16) for c in filled)}
"""
OURS_CODES = """
    cells = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="cell").as_list()
    codes = [row["colour"] for row in cells]
"""
# matplotlib's colour of each cell, written as get_numbers_drawn() writes it (with the transparency only when the
# cell is see-through, and nothing for a cell that is not drawn)
LIBRARY_CODES = """
    mesh = ax.collections[0]
    values = np.ma.filled(mesh.get_array(), np.nan).ravel()
    alpha = None if mesh.get_alpha() is None else np.ravel(mesh.get_alpha())
    codes = ["" if c[3] == 0 else to_hex(c, keep_alpha=c[3] < 1) for c in mesh.to_rgba(values, alpha=alpha)]
"""


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def _ours(build: str, read: str = "", facts: str = "") -> str:
    """simplydata code: build `chart`, then `read` (ending in the dict of numbers). With `facts` (what no simplydata
    word reads yet), the drawn figure is in fig, its first chart in ax and its chart_facts() in f."""
    if not facts:
        return _code(build, read)
    return _code(FACTS, build, f"""
        # no simplydata word reads {facts} yet
        fig = chart._render()
        ax = fig.axes[0]
        f = chart_facts(ax)
    """, read)


def _library(*parts: str) -> str:
    """Library code: the drawing parts (on `ax`, in `fig`), then chart_facts() into f and the last part, `read`."""
    return _code(LIBRARY, *parts[:-1], "f = chart_facts(ax)", parts[-1])


def _case(Case, word, title, dataset, ours, parent, label, tolerance=1e-12, r="", r_tolerance=1e-12, note="",
          option=""):
    return Case(word, title, dataset, "real data", ours=ours, parent=parent, parent_label=label,
                parent_tolerance=tolerance, r=r, r_tolerance=r_tolerance, note=note, option=option)


# ---------------------------------------------------------------- shared pieces
SB_HEATMAP = 'chart = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="DriversKilled")'
SB_WITH = 'chart = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="DriversKilled"{})'
SB_WIDE = """
    fig, ax = plt.subplots()
    wide = data.pivot_table(index="year", columns="month_of_year", values="DriversKilled", aggfunc="mean",
                            sort=False)
"""
SB_SEABORN = SB_WIDE + """
    sns.heatmap(wide, cmap="viridis", cbar=False, ax=ax)
"""
SB_LINES = 'chart = sdata.chart(data).draw_lines(x="month", y="DriversKilled")'
MT_ERRORS = """
    table = sdata.table(data)
    table.add_column("spread", "mpg / 20")
    table.add_column("low spread", "mpg / 40")
    table.add_column("wt spread", "wt / 20")
    chart = table.start_chart().draw_dots(x="wt", y="mpg")
"""
MT_SEABORN = """
    fig, ax = plt.subplots()
    sns.scatterplot(data, x="wt", y="mpg", ax=ax)
    bars = dict(fmt="none", capsize=4, elinewidth=1.5, capthick=1.5, zorder=3)
"""
SEGMENTS = """
    pieces = [s for c in ax.collections if c.__class__.__name__ == "LineCollection" for s in c.get_segments()]
    lengths = [abs(s[-1][1] - s[0][1]) + abs(s[-1][0] - s[0][0]) for s in pieces]
"""


def _colour_scale_cases(Case):
    """use_colour_scale: colour_below= and colour_above=, colour_for_empty_cells=, stretch=, log_scale="both signs"."""
    return [
        _case(Case, "use_colour_scale", "Seatbelts: drivers killed each month, white below 100 and black above 150",
              "Seatbelts", _ours(_code(TOTALS, SB_HEATMAP, """
            chart.use_colour_scale("viridis", between=[100, 150], colour_below="white", colour_above="black")
        """), _code(OURS_CODES, """
            {"white cells": codes.count("#ffffff"), "black cells": codes.count("#000000"), **colour_totals(codes)}
        """)), _library(TOTALS, SB_WIDE, """
            ends = plt.get_cmap("viridis").with_extremes(under="white", over="black")
            sns.heatmap(wide, cmap=ends, vmin=100, vmax=150, cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, """
            {"white cells": codes.count("#ffffff"), "black cells": codes.count("#000000"), **colour_totals(codes)}
        """)), "seaborn heatmap with matplotlib Colormap.with_extremes(under=, over=)", tolerance=0.0, r="""
            list(`white cells` = sum(DriversKilled < 100), `black cells` = sum(DriversKilled > 150),
                 cells = length(DriversKilled))
        """, r_tolerance=0.0, option="colour_below="),
        _case(Case, "use_colour_scale", "mtcars: average fuel use by cylinders and gears, the empty combination grey",
              "mtcars", _ours(_code(TOTALS, """
            chart = sdata.chart(data).draw_heatmap(x="cyl", y="gear", value="mpg")
            chart.use_colour_scale("viridis", colour_for_empty_cells="grey")
        """), _code(OURS_CODES, """
            {"grey cells": codes.count("#808080"), **colour_totals(codes)}
        """)), _library(TOTALS, """
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="gear", columns="cyl", values="mpg", aggfunc="mean", sort=False)
            empty = plt.get_cmap("viridis").with_extremes(bad="grey")
            sns.heatmap(wide, cmap=empty, vmin=np.nanmin(wide), vmax=np.nanmax(wide), cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, """
            {"grey cells": codes.count("#808080"), **colour_totals(codes)}
        """)), "seaborn heatmap with matplotlib Colormap.with_extremes(bad=)", tolerance=0.0, r="""
            m <- tapply(mpg, list(gear, cyl), mean)
            list(`grey cells` = sum(is.na(m)), cells = length(m))
        """, r_tolerance=0.0, option="colour_for_empty_cells="),
        _case(Case, "use_colour_scale", "Seatbelts: drivers killed each month, the colours stretched by a square root",
              "Seatbelts", _ours(_code(TOTALS, SB_HEATMAP, """
            chart.use_colour_scale("magma", stretch="square root")
        """), _code(OURS_CODES, "colour_totals(codes)")), _library(TOTALS, SB_WIDE, """
            from matplotlib.colors import PowerNorm
            stretched = PowerNorm(gamma=0.5, vmin=np.nanmin(wide), vmax=np.nanmax(wide))
            sns.heatmap(wide, cmap="magma", norm=stretched, cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, "colour_totals(codes)")), "seaborn heatmap with matplotlib PowerNorm(gamma=0.5)",
            tolerance=0.0, option="stretch="),
        _case(Case, "use_colour_scale", "Seatbelts: each month's drivers killed above or below the average, on a log "
              "scale on both sides of 0", "Seatbelts", _ours(_code(TOTALS, """
            table = sdata.table(data)
            average = float(table.get_column("DriversKilled").find_average())
            table.add_column("difference", f"DriversKilled - {average!r}")
            chart = table.start_chart().draw_heatmap(x="month_of_year", y="year", value="difference")
            chart.use_colour_scale(log_scale="both signs")
        """), _code(OURS_CODES, """
            # no simplydata word reads where the log part of the scale starts yet
            norm = chart._render().axes[0].collections[0].norm
            {"log part from": norm.linthresh, "scale high": norm.vmax, **colour_totals(codes)}
        """)), _library(TOTALS, """
            from matplotlib.colors import SymLogNorm
            data = data.assign(difference=data["DriversKilled"] - data["DriversKilled"].mean())
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="year", columns="month_of_year", values="difference", sort=False)
            sizes = np.abs(wide.to_numpy(dtype=float))
            sizes = sizes[np.isfinite(sizes) & (sizes > 0)]
            # the rule use_colour_scale's help states: without log_from=, the log part starts at the smallest size
            # in the numbers, rounded down to a power of 10 (its limit, at most 6 powers of 10 below the biggest
            # size, does not apply here: these sizes span fewer, which the line after it checks)
            start = 10.0 ** np.floor(np.log10(sizes.min()))
            assert sizes.max() / start < 10.0 ** 6
            both = SymLogNorm(linthresh=start, linscale=1.0, vmin=-sizes.max(), vmax=sizes.max(), base=10)
            sns.heatmap(wide, cmap="RdBu_r", norm=both, cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, """
            {"log part from": both.linthresh, "scale high": both.vmax, **colour_totals(codes)}
        """)), "seaborn heatmap with matplotlib SymLogNorm (base 10), the log part from the smallest size rounded "
            "down to a power of 10, as use_colour_scale's help says", tolerance=1e-12, option="log_scale="),
    ]


def _heatmap_cases(Case):
    """draw_heatmap: transparency= a column, with_true_spacing=, only_non_zero=, with_height_lines=, light_from=;
    put_colour_bar_inside, show_counts_on_colour_bar and with_one_colour_bar=."""
    return [
        _case(Case, "draw_heatmap", "Seatbelts: drivers killed each month, see-through by the rear-seat casualties "
              "(rear / 1000)", "Seatbelts", _ours(_code(TOTALS, """
            table = sdata.table(data)
            table.add_column("doubt", "rear / 1000")
            chart = table.start_chart()
            chart.draw_heatmap(x="month_of_year", y="year", value="DriversKilled", transparency="doubt")
        """), _code(OURS_CODES, """
            {"total opacity": sum(int(c[7:9], 16) if len(c) == 9 else 255 for c in codes), **colour_totals(codes)}
        """)), _library(TOTALS, SB_SEABORN, """
            doubt = data.pivot_table(index="year", columns="month_of_year", values="rear", sort=False) / 1000
            ax.collections[0].set_alpha(1 - doubt.to_numpy())
        """, _code(LIBRARY_CODES, """
            {"total opacity": sum(int(c[7:9], 16) if len(c) == 9 else 255 for c in codes), **colour_totals(codes)}
        """)), "seaborn heatmap with QuadMesh.set_alpha(1 - the column)", tolerance=0.0, option="transparency="),
        _case(Case, "draw_heatmap", "mtcars: average fuel use by carburettors (1, 2, 3, 4, 6, 8) and cylinders, each "
              "cell at its own spacing", "mtcars", _ours("""
            chart = sdata.chart(data).draw_heatmap(x="carb", y="cyl", value="mpg", with_true_spacing=True)
            cells = chart.get_numbers_drawn().as_list()
            {"cells": len(cells), "total of the middles along x": sum(row["x"] for row in cells),
             "total of the middles along y": sum(row["y"] for row in cells),
             "total mpg": sum(row["value"] for row in cells if row["value"] == row["value"])}
        """), _library("""
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="cyl", columns="carb", values="mpg", aggfunc="mean")
            mesh = ax.pcolormesh(wide.columns, wide.index, np.ma.masked_invalid(wide.to_numpy()), shading="nearest")
            corners = mesh.get_coordinates()
            middles = ((corners[:-1, :-1] + corners[1:, 1:]) / 2).reshape(-1, 2)
        """, """
            {"cells": len(middles), "total of the middles along x": middles[:, 0].sum(),
             "total of the middles along y": middles[:, 1].sum(), "total mpg": np.nansum(wide.to_numpy())}
        """), "matplotlib pcolormesh(shading=\"nearest\")", tolerance=1e-12, r="""
            m <- tapply(mpg, list(cyl, carb), mean)
            list(cells = length(m), `total mpg` = sum(m, na.rm = TRUE))
        """, r_tolerance=1e-12, option="with_true_spacing="),
        _case(Case, "draw_heatmap", "mtcars: which cylinder and gear combinations have any manual gearbox",
              "mtcars", _ours("""
            chart = sdata.chart(data).draw_heatmap(x="cyl", y="gear", value="am", only_non_zero=True)
            shown = chart.get_numbers_drawn().get_column("value")
            {"cells shown": shown.find_total(), "cells": shown.count()}
        """), _library("""
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="gear", columns="cyl", values="am", aggfunc="mean", sort=False)
            picture = ax.spy(wide.fillna(0).to_numpy(), precision=0)
        """, """
            {"cells shown": float(np.asarray(picture.get_array()).sum()), "cells": wide.size}
        """), "matplotlib spy(precision=0)", tolerance=0.0, r="""
            m <- tapply(am, list(gear, cyl), mean)
            list(`cells shown` = sum(m != 0, na.rm = TRUE), cells = length(m))
        """, r_tolerance=0.0, option="only_non_zero="),
        _case(Case, "draw_heatmap", "Seatbelts: drivers killed each month, with lines of equal height over the cells",
              "Seatbelts", _ours(_code(SB_WITH.format(", with_height_lines=True")), """
            lines = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="contour")
            heights = lines.get_column("value")
            {"heights drawn": lines.count_different_values_in("value"), "lowest": heights.find_smallest(),
             "highest": heights.find_biggest(), "points": lines.count_rows()}
        """), _library(SB_SEABORN, """
            centres = np.arange(12) + 0.5, np.arange(16) + 0.5
            lines = ax.contour(*centres, wide.to_numpy(), levels=8, colors="black", linewidths=0.8)
            drawn = [(level, len(path.vertices)) for level, path in zip(lines.levels, lines.get_paths())
                     if len(path.vertices)]
        """, """
            {"heights drawn": len(drawn), "lowest": drawn[0][0], "highest": drawn[-1][0],
             "points": sum(n for _, n in drawn)}
        """), "seaborn heatmap + matplotlib contour(levels=8) at the cell centres", tolerance=1e-12,
            option="with_height_lines="),
        _case(Case, "draw_heatmap", "Seatbelts: drivers killed each month, lit from the top left", "Seatbelts",
              _ours(SB_WITH.format(', light_from="top left"'), """
            {"cells": f["cells"][0][0], "lit colours": f["cells"][1][0],
             "total of the lit colours": float(np.nansum(f["cells"][1][1]))}
        """, "the colours of a lit picture (red, green, blue and see-through for each cell)"), _library(SB_SEABORN, """
            from matplotlib.colors import LightSource
            mesh = ax.collections[0]
            lit = LightSource(azdeg=315, altdeg=45).shade(wide.to_numpy(), cmap=mesh.cmap, norm=mesh.norm,
                                                          blend_mode="overlay")
            ax.imshow(lit, cmap=mesh.cmap, extent=(0, 12, 16, 0), aspect="auto", interpolation="nearest")
        """, """
            {"cells": f["cells"][0][0], "lit colours": f["cells"][1][0],
             "total of the lit colours": float(np.nansum(f["cells"][1][1]))}
        """), "matplotlib LightSource(azdeg=315, altdeg=45).shade(blend_mode=\"overlay\")", tolerance=1e-12,
            option="light_from="),
        _case(Case, "put_colour_bar_inside", "Seatbelts: drivers killed each month, the colour bar inside at the "
              "bottom left", "Seatbelts", _ours(_code(SB_HEATMAP, 'chart.put_colour_bar_inside("bottom left")'), """
            drawn = chart.get_numbers_drawn()
            place = f["insets"][0][0]
            {"cells": drawn.count_rows(), "total": drawn.get_column("value").find_total(),
             "left": place[0], "bottom": place[1], "width": place[2], "height": place[3],
             "bars beside the chart": len(f["colour_bars"]), "named": float(f["insets"][0][1][1] == "DriversKilled")}
        """, "a colour bar or where it is"), _library(SB_SEABORN, """
            inside = ax.inset_axes([0.065, 0.05, 0.035, 0.40])
            fig.colorbar(ax.collections[0], cax=inside, label="DriversKilled")
        """, """
            place = f["insets"][0][0]
            {"cells": f["cells"][0][0], "total": float(np.nansum(f["cells"][0][1])),
             "left": place[0], "bottom": place[1], "width": place[2], "height": place[3],
             "bars beside the chart": len(f["colour_bars"]), "named": float(f["insets"][0][1][1] == "DriversKilled")}
        """), "matplotlib inset_axes + Figure.colorbar(cax=)", tolerance=1e-12, r="""
            list(cells = length(DriversKilled), total = sum(DriversKilled))
        """, r_tolerance=1e-12),
        _case(Case, "show_counts_on_colour_bar", "Seatbelts: how many months have each colour, on the colour bar "
              "(steps at 60, 100, 140, 180, 220)", "Seatbelts", _ours(_code(SB_HEATMAP, """
            chart.use_colour_scale("viridis", steps=[60, 100, 140, 180, 220])
            chart.show_counts_on_colour_bar()
        """), """
            bar = [a for a in fig.axes if a.get_label() == "<colorbar>"][0]
            counts = [p.get_width() for p in bar.patches]
            {"60 to 100": counts[0], "100 to 140": counts[1], "140 to 180": counts[2], "180 to 220": counts[3],
             "steps": len(counts)}
        """, "inside a colour bar"), _library("""
            values = data["DriversKilled"].to_numpy(dtype=float)
            counts, _ = np.histogram(np.clip(values, 60, 220), bins=[60, 100, 140, 180, 220])
            ax = plt.subplots()[1]
        """, """
            {"60 to 100": counts[0], "100 to 140": counts[1], "140 to 180": counts[2], "180 to 220": counts[3],
             "steps": len(counts)}
        """), "NumPy histogram of the values over the steps", tolerance=0.0, r="""
            x <- pmin(pmax(DriversKilled, 60), 220)
            h <- hist(x, breaks = c(60, 100, 140, 180, 220), right = FALSE, plot = FALSE)$counts
            list(`60 to 100` = h[1], `100 to 140` = h[2], `140 to 180` = h[3], `180 to 220` = h[4])
        """, r_tolerance=0.0),
        _case(Case, "sdata.put_side_by_side", "Seatbelts: drivers killed or seriously injured and drivers killed, "
              "side by side with one colour bar", "Seatbelts", _ours("""
            drivers = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="drivers")
            killed = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="DriversKilled")
            page = sdata.put_side_by_side(drivers, killed, with_one_colour_bar=True)
            # no simplydata word reads the ends of a colour scale or counts the colour bars yet
            fig = page.as_matplotlib()
            bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
            meshes = [c for a in fig.axes if a not in bars for c in a.collections
                      if c.__class__.__name__ == "QuadMesh"]
            {"colour bars": len(bars), "first low": meshes[0].norm.vmin, "first high": meshes[0].norm.vmax,
             "second low": meshes[1].norm.vmin, "second high": meshes[1].norm.vmax}
        """), one_bar_library((1, 2), [(["drivers", "DriversKilled"], [0, 1])]),
            "seaborn heatmap on one matplotlib Normalize (autoscale over both charts) + Figure.colorbar(ax=[both])",
            tolerance=1e-12, r="""
            list(`first low` = min(c(drivers, DriversKilled)), `first high` = max(c(drivers, DriversKilled)))
        """, r_tolerance=1e-12, option="with_one_colour_bar="),
    ]


def _contour_cases(Case):
    """draw_contour: only_at= and with_decimals= on mtcars (scattered points joined onto a grid)."""
    grid = """
        from scipy.interpolate import griddata
        places = data.groupby(["wt", "hp"], as_index=False)["mpg"].mean()
        gx, gy = np.meshgrid(np.linspace(places["wt"].min(), places["wt"].max(), 100),
                             np.linspace(places["hp"].min(), places["hp"].max(), 100))
        gz = griddata((places["wt"], places["hp"]), places["mpg"], (gx, gy), method="linear")
        fig, ax = plt.subplots()
    """
    return [
        _case(Case, "draw_contour", "mtcars: the line of 20 miles per gallon over weight and horsepower", "mtcars",
              _ours("""
            chart = sdata.chart(data).draw_contour(x="wt", y="hp", z="mpg", filled=False, only_at=20,
                                                  with_numbers=False)
            line = chart.get_numbers_drawn()
            {"heights": line.count_different_values_in("value"), "height": line.get_column("value").find_biggest(),
             "points": line.count_rows(), "total along x": line.get_column("x").find_total(),
             "total along y": line.get_column("y").find_total()}
        """), _library(grid, """
            line = ax.contour(gx, gy, np.ma.masked_invalid(gz), levels=[20], cmap="viridis")
            points = np.concatenate([p.vertices for p in line.get_paths() if len(p.vertices)])
        """, """
            {"heights": len(line.levels), "height": line.levels[0], "points": len(points),
             "total along x": points[:, 0].sum(), "total along y": points[:, 1].sum()}
        """), "SciPy griddata + matplotlib contour(levels=[20])", tolerance=1e-12, option="only_at="),
        _case(Case, "draw_contour", "mtcars: lines of equal fuel use over weight and horsepower, written with 1 "
              "decimal", "mtcars", _ours("""
            chart = sdata.chart(data).draw_contour(x="wt", y="hp", z="mpg", filled=False, with_decimals=1)
            lines = chart.get_numbers_drawn()
            heights = lines.get_column("value")
            drawn = {round(float(v), 1) for v in heights}
            # which lines are long enough to carry their number depends on the size of the letters, so the numbers
            # written are checked against the heights drawn, not counted
            written = chart.get_text_drawn().keep_rows_where("part", is_equal_to="note").as_list()
            {"heights drawn": lines.count_different_values_in("value"), "lowest": heights.find_smallest(),
             "highest": heights.find_biggest(), "some written": float(len(written) > 0),
             "with 1 decimal": float(all(len(row["text"].split(".")[1]) == 1 for row in written)),
             "each a height drawn": float(all(float(row["text"]) in drawn for row in written))}
        """), _library(grid, """
            lines = ax.contour(gx, gy, np.ma.masked_invalid(gz), levels=10, cmap="viridis")
            drawn = [level for level, path in zip(lines.levels, lines.get_paths()) if len(path.vertices)]
            written = ax.clabel(lines, fmt="%.1f", fontsize="small")
        """, """
            {"heights drawn": len(drawn), "lowest": drawn[0], "highest": drawn[-1],
             "some written": float(len(written) > 0),
             "with 1 decimal": float(all(len(t.get_text().split(".")[1]) == 1 for t in written)),
             "each a height drawn": float(all(float(t.get_text()) in {round(v, 1) for v in drawn} for t in written))}
        """), "SciPy griddata + matplotlib contour(levels=10) and clabel(fmt=\"%.1f\")", tolerance=1e-12,
            option="with_decimals="),
    ]


def _lines_cases(Case):
    """shade_where, write_names_at_end_of_lines, draw_lines colour_changes_with= and empty_cells=, draw_area
    joined_by= with down_to= and stacked="stream", draw_band(y=)."""
    return [
        _case(Case, "shade_where", "Seatbelts: drivers killed each month, the months after the seat-belt law shaded",
              "Seatbelts", _ours(_code(SB_LINES, 'chart.shade_where("law == 1")'), """
            band = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="band")
            {"shaded from": band.get_column("x").find_smallest(), "shaded to": band.get_column("x").find_biggest(),
             "from the bottom": band.get_column("low").find_smallest(),
             "to the top": band.get_column("high").find_biggest()}
        """), _library("""
            fig, ax = plt.subplots()
            sns.lineplot(data, x="month", y="DriversKilled", errorbar=None, ax=ax)
            holds = (data["law"] == 1).groupby(data["month"]).any()
            x, on = holds.index.to_numpy(dtype=float), holds.to_numpy()
            middles = (x[:-1] + x[1:]) / 2
            left, right = np.r_[x[:1], middles], np.r_[middles, x[-1:]]
            starts, ends = on & ~np.r_[False, on[:-1]], on & ~np.r_[on[1:], False]
            edges = np.column_stack([left[starts], right[ends], right[ends]]).ravel()
            tops = np.tile([1.0, 1.0, np.nan], starts.sum())
            shade = ax.fill_between(edges, 0, tops, color="grey", alpha=0.2, transform=ax.get_xaxis_transform())
            corners = np.concatenate([p.vertices for p in shade.get_paths()])
        """, """
            {"shaded from": corners[:, 0].min(), "shaded to": corners[:, 0].max(),
             "from the bottom": corners[:, 1].min(), "to the top": corners[:, 1].max()}
        """), "matplotlib fill_between from halfway before to halfway after each stretch (transform="
            "get_xaxis_transform())", tolerance=1e-12,
            r="""
            list(`shaded from` = min(month[law == 1]) - 0.5, `shaded to` = max(month[law == 1]))
        """, r_tolerance=1e-12),
        _case(Case, "write_names_at_end_of_lines", "warpbreaks: average breaks by tension for each wool, named at "
              "the end of each line", "warpbreaks", _ours("""
            chart = sdata.chart(data).draw_lines(x="tension", y="breaks", colour="wool")
            chart.write_names_at_end_of_lines()
            text = chart.get_text_drawn()
            names = {row["text"]: row["where"] for row in text.as_list() if row["part"] == "name at end of line"}
            legend = [row for row in text.as_list() if row["part"].startswith("legend")]
            {"names": len(names), "wool A at": float(names["A"].split(", ")[1]),
             "wool B at": float(names["B"].split(", ")[1]), "legend entries": len(legend)}
        """), _library("""
            fig, ax = plt.subplots()
            sns.lineplot(data, x="tension", y="breaks", hue="wool", errorbar=None, ax=ax)
            ax.get_legend().remove()
            for wool, rows in data.groupby("wool", sort=False):
                last = rows.groupby("tension", sort=False)["breaks"].mean()
                ax.annotate(wool, (2, last.iloc[-1]), xytext=(6, 0), textcoords="offset points")
        """, """
            ends = {t.get_text(): t.xy[1] for t in ax.texts}
            {"names": len(ends), "wool A at": ends["A"], "wool B at": ends["B"], "legend entries": 0}
        """), "seaborn lineplot + matplotlib annotate at the last point", tolerance=1e-5, r="""
            m <- tapply(breaks, list(wool, tension), mean)
            list(`wool A at` = m["A", "H"], `wool B at` = m["B", "H"])
        """, r_tolerance=1e-5,
            note="get_text_drawn() writes where each name points to 6 significant digits, hence the tolerance."),
        _case(Case, "draw_lines", "Seatbelts: drivers killed each month, the line coloured by the front-seat "
              "casualties", "Seatbelts", _ours(_code(TOTALS, """
            chart = sdata.chart(data).draw_lines(x="month", y="DriversKilled", colour_changes_with="front")
            # a slanting piece is read as its two ends, a level or upright one as one row with its low and high ends
            rows, colours, at = chart.get_numbers_drawn().as_list(), [], 0
            while at < len(rows):
                colours.append(rows[at]["colour"])
                at += 2 if rows[at]["low"] != rows[at]["low"] else 1
            totals = colour_totals(colours)
        """), """
            {"pieces": totals["cells"], "red total": totals["red total"], "green total": totals["green total"],
             "blue total": totals["blue total"], "scale low": f["colour_bars"][0][1][0],
             "scale high": f["colour_bars"][0][1][1]}
        """, "the colour bar"), _library(TOTALS, """
            from matplotlib.collections import LineCollection
            fig, ax = plt.subplots()
            points = data[["month", "DriversKilled"]].to_numpy(dtype=float)
            front = data["front"].to_numpy(dtype=float)
            lines = LineCollection(np.stack([points[:-1], points[1:]], axis=1), cmap="viridis", linewidths=2)
            lines.set_array((front[:-1] + front[1:]) / 2)
            lines.set_clim(front.min(), front.max())
            ax.add_collection(lines)
            fig.colorbar(lines, ax=ax, label="front")
        """, """
            totals = colour_totals([to_hex(c) for c in lines.cmap(lines.norm(lines.get_array()))])
            {"pieces": totals["cells"], "red total": totals["red total"], "green total": totals["green total"],
             "blue total": totals["blue total"], "scale low": f["colour_bars"][0][1][0],
             "scale high": f["colour_bars"][0][1][1]}
        """), "matplotlib LineCollection(array=, cmap=\"viridis\") with set_clim", tolerance=1e-12, r="""
            list(pieces = length(month) - 1, `scale low` = min(front), `scale high` = max(front))
        """, r_tolerance=1e-12, option="colour_changes_with="),
        _case(Case, "draw_lines", "airquality: daily ozone in New York, May to September 1973, the line broken at "
              "the 37 empty days", "airquality (R datasets)", _ours("""
            table = sdata.table(data)
            table.add_row_number_column("day")
            chart = table.start_chart().draw_lines(x="day", y="Ozone", empty_cells="break the line")
            points = chart.get_numbers_drawn().as_list()
            {"points": len(points), "empty points": sum(row["y"] != row["y"] for row in points),
             "total ozone": sum(row["y"] for row in points if row["y"] == row["y"])}
        """), _library("""
            fig, ax = plt.subplots()
            line, = ax.plot(np.arange(len(data)), data["Ozone"], linewidth=2)
            y = np.asarray(line.get_ydata(), dtype=float)
        """, """
            {"points": len(y), "empty points": int(np.isnan(y).sum()), "total ozone": np.nansum(y)}
        """), "matplotlib plot with NaN (a gap at each empty value)", tolerance=0.0, r="""
            list(points = length(Ozone), `empty points` = sum(is.na(Ozone)), `total ozone` = sum(Ozone, na.rm = TRUE))
        """, r_tolerance=0.0, option="empty_cells="),
        _case(Case, "draw_lines", "Lake Huron: the level each year (1875-1972), dashes 6 long with gaps of 2",
              "Lake Huron", _ours('chart = sdata.chart(data).draw_lines(x="year", y="level", dashed=[6, 2])', """
            line = ax.lines[0]
            offset, (dash, gap) = line._unscaled_dash_pattern
            {"points": len(line.get_xdata()), "total level": float(sum(line.get_ydata())), "dash": dash, "gap": gap}
        """, "a line's dash pattern"), _library("""
            fig, ax = plt.subplots()
            sns.lineplot(data, x="year", y="level", linestyle=(0, (6, 2)), errorbar=None, ax=ax)
            line = ax.lines[0]
            offset, (dash, gap) = line._unscaled_dash_pattern
        """, """
            {"points": len(line.get_xdata()), "total level": float(sum(line.get_ydata())), "dash": dash, "gap": gap}
        """), "seaborn lineplot(linestyle=(0, (6, 2)))", tolerance=1e-12, r="""
            list(points = length(level), `total level` = sum(level))
        """, r_tolerance=1e-12, option="dashed="),
        _case(Case, "draw_lines", "Lake Huron: the level each year (1875-1972), a dot on every 10th year",
              "Lake Huron", _ours('chart = sdata.chart(data).draw_lines(x="year", y="level", with_dots_every=10)', """
            line = ax.lines[0]
            every = line.get_markevery()
            xs, ys = list(line.get_xdata())[::every], list(line.get_ydata())[::every]
            {"dots": len(xs), "first dot": float(xs[0]), "last dot": float(xs[-1]),
             "total level at dots": float(sum(ys)), "round dots": int(line.get_marker() == "o")}
        """, "which points of a line carry a dot"), _library("""
            fig, ax = plt.subplots()
            sns.lineplot(data, x="year", y="level", marker="o", markevery=10, errorbar=None, ax=ax)
            line = ax.lines[0]
            every = line.get_markevery()
            xs, ys = list(line.get_xdata())[::every], list(line.get_ydata())[::every]
        """, """
            {"dots": len(xs), "first dot": float(xs[0]), "last dot": float(xs[-1]),
             "total level at dots": float(sum(ys)), "round dots": int(line.get_marker() == "o")}
        """), "seaborn lineplot(marker=\"o\", markevery=10)", tolerance=1e-12, r="""
            at <- seq(1, length(year), by = 10)
            list(dots = length(at), `first dot` = year[1], `last dot` = year[max(at)],
                 `total level at dots` = sum(level[at]))
        """, r_tolerance=1e-12, option="with_dots_every="),
        _case(Case, "draw_area", "Lake Huron: the level each year (1875-1972) as steps, filled down to 575 feet",
              "Lake Huron", _ours("""
            chart = sdata.chart(data)
            chart.draw_area(x="year", y="level", joined_by="steps", down_to=575)
            band = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="band")
            {"corners along the top": band.count_rows(), "filled down to": band.get_column("low").find_smallest(),
             "highest": band.get_column("high").find_biggest(), "first year": band.get_column("x").find_smallest(),
             "last year": band.get_column("x").find_biggest()}
        """), _library("""
            fig, ax = plt.subplots()
            area = ax.fill_between(data["year"], data["level"], 575, step="post", alpha=0.35, linewidth=0)
            corners = np.concatenate([p.vertices for p in area.get_paths()])
            top = corners[corners[:, 1] > 575]
        """, """
            {"corners along the top": len(top), "filled down to": corners[:, 1].min(), "highest": corners[:, 1].max(),
             "first year": corners[:, 0].min(), "last year": corners[:, 0].max()}
        """), "matplotlib fill_between(step=\"post\") down to 575", tolerance=1e-12, r="""
            list(`corners along the top` = 2 * length(level) - 1, highest = max(level), `first year` = min(year),
                 `last year` = max(year))
        """, r_tolerance=1e-12, option="joined_by="),
        _case(Case, "draw_area", "mtcars: average fuel use by gears for each number of cylinders, as a streamgraph",
              "mtcars", _ours("""
            chart = sdata.chart(data).draw_area(x="gear", y="mpg", colour="cyl", stacked="stream")
            band = chart.get_numbers_drawn()
            {"bands": band.count_different_values_in("series"), "lowest": band.get_column("low").find_smallest(),
             "highest": band.get_column("high").find_biggest()}
        """), _library("""
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="gear", columns="cyl", values="mpg", aggfunc="mean", sort=False).sort_index()
            ax.stackplot(wide.index, *[wide[c].fillna(0) for c in wide.columns], baseline="weighted_wiggle")
            corners = np.concatenate([p.vertices for c in ax.collections for p in c.get_paths()])
        """, """
            {"bands": len(ax.collections), "lowest": corners[:, 1].min(), "highest": corners[:, 1].max()}
        """), "matplotlib stackplot(baseline=\"weighted_wiggle\")", tolerance=1e-12, option="stacked="),
        _case(Case, "draw_band", "Lake Huron: the level each year plus and minus 1 foot, as a band lying on its side",
              "Lake Huron", _ours("""
            table = sdata.table(data)
            table.add_column("low", "level - 1")
            table.add_column("high", "level + 1")
            band = table.start_chart().draw_band(y="year", between=["low", "high"]).get_numbers_drawn()
            {"leftmost": band.get_column("low").find_smallest(), "rightmost": band.get_column("high").find_biggest(),
             "first year": band.get_column("y").find_smallest(), "last year": band.get_column("y").find_biggest(),
             "years": band.count_rows()}
        """), _library("""
            fig, ax = plt.subplots()
            band = ax.fill_betweenx(data["year"], data["level"] - 1, data["level"] + 1, alpha=0.25, linewidth=0)
            corners = np.concatenate([p.vertices for p in band.get_paths()])
        """, """
            {"leftmost": corners[:, 0].min(), "rightmost": corners[:, 0].max(), "first year": corners[:, 1].min(),
             "last year": corners[:, 1].max(), "years": len(np.unique(corners[:, 1]))}
        """), "matplotlib fill_betweenx", tolerance=1e-12, r="""
            list(leftmost = min(level) - 1, rightmost = max(level) + 1, years = length(year))
        """, r_tolerance=1e-12, option="y="),
    ]


def _bars_and_errors_cases(Case):
    """draw_bars(drawn_as="hats") and draw_error_bars column= (two columns) with column_x=, every= with
    with_arrow=, drawn_as="rectangles"."""
    return [
        _case(Case, "draw_bars", "warpbreaks: average breaks by tension, wool A as bars and wool B as hats",
              "warpbreaks", _ours("""
            chart = sdata.chart(data).draw_bars(x="tension", y="breaks", colour="wool", drawn_as="hats")
            bars = chart.get_numbers_drawn().as_list()
            base = [row["y"] for row in bars if row["series"] == "A"]
            hats = [row["y"] for row in bars if row["series"] == "B"]
            {"base L": base[0], "base M": base[1], "base H": base[2], "hat L": hats[0], "hat M": hats[1],
             "hat H": hats[2]}
        """), _library("""
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="tension", columns="wool", values="breaks", aggfunc="mean", sort=False)
            where = np.arange(len(wide))
            base = ax.bar(where, wide["A"], width=0.6)
            hats = ax.bar(where, wide["B"] - wide["A"], bottom=wide["A"], width=0.6, fill=False, linewidth=2)
        """, """
            b, h = [p.get_height() for p in base], [p.get_height() for p in hats]
            {"base L": b[0], "base M": b[1], "base H": b[2], "hat L": h[0], "hat M": h[1], "hat H": h[2]}
        """), "matplotlib bar twice (the second with bottom= and fill=False)", tolerance=1e-12, r="""
            m <- tapply(breaks, list(wool, tension), mean)
            list(`base L` = m["A", "L"], `base M` = m["A", "M"], `base H` = m["A", "H"],
                 `hat L` = m["B", "L"] - m["A", "L"], `hat M` = m["B", "M"] - m["A", "M"],
                 `hat H` = m["B", "H"] - m["A", "H"])
        """, r_tolerance=1e-12, option="drawn_as="),
        _case(Case, "draw_error_bars", "mtcars: fuel use against weight, error bars of mpg / 40 below and mpg / 20 "
              "above, and wt / 20 along x", "mtcars", _ours(_code(MT_ERRORS, """
            chart.draw_error_bars(column=["low spread", "spread"], column_x="wt spread")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="error bar").as_list()
            {"error bars": len(bars), "total length": sum(row["high"] - row["low"] for row in bars)}
        """)), _library(MT_SEABORN, """
            ax.errorbar(data["wt"], data["mpg"], yerr=[data["mpg"] / 40, data["mpg"] / 20], xerr=data["wt"] / 20,
                        **bars)
        """, _code(SEGMENTS, """
            {"error bars": len(pieces), "total length": sum(lengths)}
        """)), "matplotlib errorbar(yerr=[below, above], xerr=)", tolerance=1e-12, r="""
            list(`error bars` = 2 * length(mpg), `total length` = sum(mpg / 40 + mpg / 20) + sum(2 * wt / 20))
        """, r_tolerance=1e-12, option="column_x="),
        _case(Case, "draw_error_bars", "mtcars: fuel use against weight, an error bar on every 4th car, each value "
              "only an upper limit", "mtcars", _ours(_code(MT_ERRORS, """
            chart.draw_error_bars(column="spread", every=4, with_arrow="down")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="error bar").as_list()
        """), """
            arrows = sum(len(line.get_xdata()) for line in ax.lines if str(line.get_marker()) not in ("None", "_"))
            {"error bars": len(bars), "total length": sum(row["high"] - row["low"] for row in bars),
             "arrow ends": arrows}
        """, "the marks at the end of an error bar"), _library(MT_SEABORN, """
            ax.errorbar(data["wt"], data["mpg"], yerr=data["mpg"] / 20, errorevery=4, uplims=True, **bars)
        """, _code(SEGMENTS, """
            arrows = sum(len(line.get_xdata()) for line in ax.lines if str(line.get_marker()) not in ("None", "_"))
            {"error bars": len(pieces), "total length": sum(lengths), "arrow ends": arrows}
        """)), "matplotlib errorbar(errorevery=4, uplims=True)", tolerance=1e-12, r="""
            kept <- seq(1, length(mpg), by = 4)
            list(`error bars` = length(kept), `total length` = sum(mpg[kept] / 20))
        """, r_tolerance=1e-12, option="every="),
        _case(Case, "draw_error_bars", "Fisher's iris: sepal width against sepal length, each flower's petal width / "
              "4 and petal length / 10 as a see-through rectangle", "iris", _ours("""
            table = sdata.table(data)
            table.add_column("width error", "`Petal.Width` / 4")
            table.add_column("length error", "`Petal.Length` / 10")
            chart = table.start_chart().draw_dots(x="Sepal.Length", y="Sepal.Width")
            chart.draw_error_bars(column="width error", column_x="length error", drawn_as="rectangles")
        """, """
            boxes = [shape[1] for shape in f["shapes"]]
            {"rectangles": len(boxes), "total width": sum(b[:, 0].max() - b[:, 0].min() for b in boxes),
             "total height": sum(b[:, 1].max() - b[:, 1].min() for b in boxes)}
        """, "the corners of a rectangle"), _library("""
            from matplotlib.collections import PatchCollection
            from matplotlib.patches import Rectangle
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="Sepal.Length", y="Sepal.Width", ax=ax)
            xe, ye = data["Petal.Length"] / 10, data["Petal.Width"] / 4
            ax.add_collection(PatchCollection([Rectangle((x - a, y - b), 2 * a, 2 * b) for x, y, a, b in
                                               zip(data["Sepal.Length"], data["Sepal.Width"], xe, ye)], alpha=0.3))
        """, """
            boxes = [shape[1] for shape in f["shapes"]]
            {"rectangles": len(boxes), "total width": sum(b[:, 0].max() - b[:, 0].min() for b in boxes),
             "total height": sum(b[:, 1].max() - b[:, 1].min() for b in boxes)}
        """), "matplotlib PatchCollection of Rectangles", tolerance=1e-12, r="""
            list(rectangles = length(Petal.Width), `total width` = sum(2 * Petal.Length / 10),
                 `total height` = sum(2 * Petal.Width / 4))
        """, r_tolerance=1e-12, option="drawn_as="),
    ]


def _spectrum_cases(Case):
    """find_spectrum_of show="angle" and "phase" against matplotlib's angle_spectrum and phase_spectrum;
    draw_spectrum with two columns against SciPy's coherence and csd."""
    welch = """
        from scipy import signal
        ordered = data.sort_values("month")
        a, b = ordered["drivers"].to_numpy(dtype=float), ordered["front"].to_numpy(dtype=float)
        piece = 256 if len(a) >= 256 * 4.5 else int(len(a) // 4.5)
        ax = plt.subplots()[1]
    """
    return [
        _case(Case, "table.find_spectrum_of", "Lake Huron: the angle of each frequency of the yearly level",
              "Lake Huron", _ours("""
            rows = sdata.table(data).find_spectrum_of("level", sorted_by="year", show="angle").as_list()
            {"frequencies": len(rows), "angle at the 2nd": rows[1]["angle"], "angle at the 3rd": rows[2]["angle"],
             "size of the angle at the last": abs(rows[-1]["angle"]),
             "total size": sum(abs(row["angle"]) for row in rows),
             "top frequency": rows[-1]["frequency"]}
        """), _library("""
            from matplotlib import mlab
            ordered = data.sort_values("year")
            angle, freqs = mlab.angle_spectrum(ordered["level"].to_numpy(dtype=float), Fs=1.0, window=mlab.window_none)
            angle = np.degrees(angle)
            ax = plt.subplots()[1]
        """, """
            {"frequencies": len(freqs), "angle at the 2nd": angle[1], "angle at the 3rd": angle[2],
             "size of the angle at the last": abs(angle[-1]), "total size": np.abs(angle).sum(),
             "top frequency": freqs[-1]}
        """), "matplotlib mlab.angle_spectrum(window=window_none), in degrees", tolerance=1e-9, option="show="),
        _case(Case, "table.find_spectrum_of", "Lake Huron: the phase (unwrapped) of each frequency of the yearly level",
              "Lake Huron", _ours("""
            rows = sdata.table(data).find_spectrum_of("level", sorted_by="year", show="phase").as_list()
            {"frequencies": len(rows), "phase at the 2nd": rows[1]["phase"], "phase at the last": rows[-1]["phase"],
             "total": sum(row["phase"] for row in rows)}
        """), _library("""
            from matplotlib import mlab
            ordered = data.sort_values("year")
            phase, freqs = mlab.phase_spectrum(ordered["level"].to_numpy(dtype=float), Fs=1.0, window=mlab.window_none)
            phase = np.degrees(phase)
            ax = plt.subplots()[1]
        """, """
            {"frequencies": len(freqs), "phase at the 2nd": phase[1], "phase at the last": phase[-1],
             "total": phase.sum()}
        """), "matplotlib mlab.phase_spectrum(window=window_none), in degrees", tolerance=1e-9, option="show="),
        _case(Case, "draw_spectrum", "Seatbelts: how closely drivers killed or injured and front-seat casualties "
              "follow each other at each frequency (coherence)", "Seatbelts", _ours("""
            chart = sdata.chart(data).draw_spectrum("drivers", "front", sorted_by="month", show="coherence")
            line = chart.get_numbers_drawn().get_column("y")
            {"frequencies": line.count(), "total": line.find_total(), "highest": line.find_biggest(),
             "lowest": line.find_smallest()}
        """), _library(welch, """
            f, c = signal.coherence(a, b, fs=1.0, window="hann", nperseg=piece, noverlap=piece // 2,
                                    detrend="constant")
            c = c[f > 0]
        """, """
            {"frequencies": len(c), "total": c.sum(), "highest": c.max(), "lowest": c.min()}
        """), "SciPy signal.coherence (Welch, Hann window, half overlap)", tolerance=1e-9, option="show="),
        _case(Case, "draw_spectrum", "Seatbelts: the power drivers killed or injured and front-seat casualties share "
              "at each frequency (cross power)", "Seatbelts", _ours("""
            chart = sdata.chart(data).draw_spectrum("drivers", "front", sorted_by="month", show="cross power")
            line = chart.get_numbers_drawn().get_column("y")
            {"frequencies": line.count(), "total": line.find_total(), "highest": line.find_biggest()}
        """), _library(welch, """
            f, p = signal.csd(a, b, fs=1.0, window="hann", nperseg=piece, noverlap=piece // 2, detrend="constant",
                              scaling="density")
            p = np.abs(p[f > 0])
        """, """
            {"frequencies": len(p), "total": p.sum(), "highest": p.max()}
        """), "SciPy signal.csd (Welch, Hann window, half overlap), its size", tolerance=1e-9, option="show="),
    ]


# matplotlib's side of with_one_colour_bar=: each chart a seaborn heat map on one shared Normalize, whose ends
# matplotlib finds itself (Normalize.autoscale over the numbers of every chart that shares it), and one colour bar for
# those charts (Figure.colorbar(ax=[their axes])); then read back as PAGE_ENDS reads the simplydata page
def one_bar_library(layout, groups):
    """Library code: plt.subplots(*layout); groups is a list of (columns, [index of the axes]) sharing one bar."""
    return _library(f"""
        from matplotlib.colors import Normalize
        fig, axes = plt.subplots(*{layout!r}, squeeze=False)
        axes = list(axes.ravel())
        for columns, places in {groups!r}:
            wides = [data.pivot_table(index="year", columns="month_of_year", values=c, aggfunc="mean", sort=False)
                     for c in columns]
            shared = Normalize()
            numbers = np.concatenate([w.to_numpy(dtype=float).ravel() for w in wides])
            shared.autoscale(np.ma.masked_invalid(numbers))  # empty cells are not numbers
            for wide, place in zip(wides, places):
                sns.heatmap(wide, cmap="viridis", norm=shared, cbar=False, ax=axes[place])
            fig.colorbar(axes[places[0]].collections[0], ax=[axes[p] for p in places])
        ax = axes[0]
    """, """
        bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
        meshes = [c for a in fig.axes if a not in bars for c in a.collections if c.__class__.__name__ == "QuadMesh"]
    """, READ_ENDS)


READ_ENDS = """
    {"colour bars": len(bars), "first low": meshes[0].norm.vmin, "first high": meshes[0].norm.vmax,
     "second low": meshes[1].norm.vmin, "second high": meshes[1].norm.vmax}
"""


PAGE_ENDS = """
    # no simplydata word reads the ends of a colour scale or counts the colour bars yet
    fig = page.as_matplotlib()
    bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
    meshes = [c for a in fig.axes if a not in bars for c in a.collections if c.__class__.__name__ == "QuadMesh"]
"""


def _more_option_cases(Case):
    """The options that share a call underneath with an option above, each on its own example: colour_above=,
    log_from=, with_numbers=, down_to=, column= with two columns, with_arrow=, and with_one_colour_bar= on the other
    page words and on draw_one_chart_for_each_group_in."""
    grid = """
        from scipy.interpolate import griddata
        places = data.groupby(["wt", "hp"], as_index=False)["mpg"].mean()
        gx, gy = np.meshgrid(np.linspace(places["wt"].min(), places["wt"].max(), 100),
                             np.linspace(places["hp"].min(), places["hp"].max(), 100))
        gz = griddata((places["wt"], places["hp"]), places["mpg"], (gx, gy), method="linear")
        fig, ax = plt.subplots()
    """
    return [
        _case(Case, "use_colour_scale", "Seatbelts: drivers killed each month, black above 150", "Seatbelts",
              _ours(_code(TOTALS, SB_HEATMAP, """
            chart.use_colour_scale("viridis", between=[60, 150], colour_above="black")
        """), _code(OURS_CODES, """
            {"black cells": codes.count("#000000"), **colour_totals(codes)}
        """)), _library(TOTALS, SB_WIDE, """
            above = plt.get_cmap("viridis").with_extremes(over="black")
            sns.heatmap(wide, cmap=above, vmin=60, vmax=150, cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, """
            {"black cells": codes.count("#000000"), **colour_totals(codes)}
        """)), "seaborn heatmap with matplotlib Colormap.with_extremes(over=)", tolerance=0.0, r="""
            list(`black cells` = sum(DriversKilled > 150), cells = length(DriversKilled))
        """, r_tolerance=0.0, option="colour_above="),
        _case(Case, "use_colour_scale", "Seatbelts: each month's drivers killed above or below the average, the log "
              "part of the scale from 10", "Seatbelts", _ours(_code(TOTALS, """
            table = sdata.table(data)
            average = float(table.get_column("DriversKilled").find_average())
            table.add_column("difference", f"DriversKilled - {average!r}")
            chart = table.start_chart().draw_heatmap(x="month_of_year", y="year", value="difference")
            chart.use_colour_scale(log_scale="both signs", log_from=10)
        """), _code(OURS_CODES, """
            # no simplydata word reads where the log part of the scale starts yet
            norm = chart._render().axes[0].collections[0].norm
            {"log part from": norm.linthresh, "scale high": norm.vmax, **colour_totals(codes)}
        """)), _library(TOTALS, """
            from matplotlib.colors import SymLogNorm
            data = data.assign(difference=data["DriversKilled"] - data["DriversKilled"].mean())
            fig, ax = plt.subplots()
            wide = data.pivot_table(index="year", columns="month_of_year", values="difference", sort=False)
            half = np.abs(wide.to_numpy()).max()
            both = SymLogNorm(linthresh=10, linscale=1.0, vmin=-half, vmax=half, base=10)
            sns.heatmap(wide, cmap="RdBu_r", norm=both, cbar=False, ax=ax)
        """, _code(LIBRARY_CODES, """
            {"log part from": both.linthresh, "scale high": both.vmax, **colour_totals(codes)}
        """)), "seaborn heatmap with matplotlib SymLogNorm(linthresh=10)", tolerance=1e-12, option="log_from="),
        _case(Case, "draw_contour", "mtcars: bands of equal fuel use over weight and horsepower, with the heights "
              "written on their edges", "mtcars", _ours("""
            chart = sdata.chart(data).draw_contour(x="wt", y="hp", z="mpg", with_numbers=True)
            bands = chart.get_numbers_drawn()
            heights = {float(v) for v in bands.get_column("value")}
            # which edges are long enough to carry their number depends on the size of the letters, so the numbers
            # written are checked against the heights of the edges, not counted
            written = chart.get_text_drawn().keep_rows_where("part", is_equal_to="note").as_list()
            filled = bands.keep_rows_where("layer", is_equal_to=0)  # the bands; layer 1 holds their edges
            {"bands": filled.count_different_values_in("value"), "some written": float(len(written) > 0),
             "each the height of an edge": float(all(any(abs(float(row["text"]) - h) < 1e-9 for h in heights)
                                                     for row in written))}
        """), _library(grid, """
            bands = ax.contourf(gx, gy, np.ma.masked_invalid(gz), levels=10, cmap="viridis")
            edges = ax.contour(bands, colors="white", linewidths=0.5, alpha=0.6, linestyles="solid")
            written = ax.clabel(edges, colors="black", fontsize="small")
            levels = {float(v) for v in bands.levels}
        """, """
            {"bands": sum(1 for p in bands.get_paths() if len(p.vertices)), "some written": float(len(written) > 0),
             "each the height of an edge": float(all(any(abs(float(t.get_text()) - h) < 1e-9 for h in levels)
                                                     for t in written))}
        """), "SciPy griddata + matplotlib contourf, contour of its edges and clabel", tolerance=0.0,
            option="with_numbers="),
        _case(Case, "draw_area", "Lake Huron: the level each year, filled down to 575 feet", "Lake Huron", _ours("""
            chart = sdata.chart(data).draw_area(x="year", y="level", down_to=575)
            band = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="band")
            {"years": band.count_rows(), "filled down to": band.get_column("low").find_smallest(),
             "lowest top": band.get_column("high").find_smallest(), "highest": band.get_column("high").find_biggest(),
             "total height": band.get_column("high").find_total() - band.get_column("low").find_total()}
        """), _library("""
            fig, ax = plt.subplots()
            area = ax.fill_between(data["year"], data["level"], 575, alpha=0.35, linewidth=0)
            corners = np.concatenate([p.vertices for p in area.get_paths()])
            top = corners[corners[:, 1] > 575]
        """, """
            {"years": len(top), "filled down to": corners[:, 1].min(), "lowest top": top[:, 1].min(),
             "highest": top[:, 1].max(), "total height": (top[:, 1] - 575).sum()}
        """), "matplotlib fill_between(y, 575)", tolerance=1e-12, r="""
            list(years = length(level), `lowest top` = min(level), highest = max(level),
                 `total height` = sum(level - 575))
        """, r_tolerance=1e-12, option="down_to="),
        _case(Case, "draw_error_bars", "mtcars: fuel use against weight, error bars of mpg / 40 below and mpg / 20 "
              "above", "mtcars", _ours(_code(MT_ERRORS, """
            chart.draw_error_bars(column=["low spread", "spread"])
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="error bar")
            {"error bars": bars.count_rows(), "lowest end": bars.get_column("low").find_smallest(),
             "highest end": bars.get_column("high").find_biggest(),
             "total length": bars.get_column("high").find_total() - bars.get_column("low").find_total()}
        """)), _library(MT_SEABORN, """
            ax.errorbar(data["wt"], data["mpg"], yerr=[data["mpg"] / 40, data["mpg"] / 20], **bars)
        """, _code(SEGMENTS, """
            ends = np.concatenate([[s[0][1], s[-1][1]] for s in pieces])
            {"error bars": len(pieces), "lowest end": ends.min(), "highest end": ends.max(),
             "total length": sum(lengths)}
        """)), "matplotlib errorbar(yerr=[below, above])", tolerance=1e-12, r="""
            list(`error bars` = length(mpg), `lowest end` = min(mpg - mpg / 40), `highest end` = max(mpg + mpg / 20),
                 `total length` = sum(mpg / 40 + mpg / 20))
        """, r_tolerance=1e-12, option="column="),
        _case(Case, "draw_error_bars", "mtcars: fuel use against weight, each value only a lower limit (an arrow "
              "up)", "mtcars", _ours(_code(MT_ERRORS, """
            chart.draw_error_bars(column="spread", with_arrow="up")
            bars = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="error bar").as_list()
        """), """
            arrows = sum(len(line.get_xdata()) for line in ax.lines if str(line.get_marker()) not in ("None", "_"))
            {"error bars": len(bars), "total length": sum(row["high"] - row["low"] for row in bars),
             "arrow ends": arrows}
        """, "the marks at the end of an error bar"), _library(MT_SEABORN, """
            ax.errorbar(data["wt"], data["mpg"], yerr=data["mpg"] / 20, lolims=True, **bars)
        """, _code(SEGMENTS, """
            arrows = sum(len(line.get_xdata()) for line in ax.lines if str(line.get_marker()) not in ("None", "_"))
            {"error bars": len(pieces), "total length": sum(lengths), "arrow ends": arrows}
        """)), "matplotlib errorbar(lolims=True)", tolerance=1e-12, r="""
            list(`error bars` = length(mpg), `total length` = sum(mpg / 20))
        """, r_tolerance=1e-12, option="with_arrow="),
        _case(Case, "sdata.put_one_above_other", "Seatbelts: drivers killed or seriously injured above drivers "
              "killed, with one colour bar", "Seatbelts", _ours(_code("""
            drivers = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="drivers")
            killed = sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value="DriversKilled")
            page = sdata.put_one_above_other(drivers, killed, with_one_colour_bar=True)
        """, PAGE_ENDS, """
            {"colour bars": len(bars), "first low": meshes[0].norm.vmin, "first high": meshes[0].norm.vmax,
             "second low": meshes[1].norm.vmin, "second high": meshes[1].norm.vmax}
        """)), one_bar_library((2, 1), [(["drivers", "DriversKilled"], [0, 1])]),
            "seaborn heatmap on one matplotlib Normalize (autoscale over both charts) + Figure.colorbar(ax=[both])",
            tolerance=1e-12, r="""
            list(`first low` = min(c(drivers, DriversKilled)), `first high` = max(c(drivers, DriversKilled)))
        """, r_tolerance=1e-12, option="with_one_colour_bar="),
        _case(Case, "sdata.put_in_rows_and_columns", "Seatbelts: drivers, drivers killed, front and rear seats in two "
              "rows, one colour bar for each row", "Seatbelts", _ours(_code("""
            charts = [sdata.chart(data).draw_heatmap(x="month_of_year", y="year", value=column)
                      for column in ("drivers", "DriversKilled", "front", "rear")]
            page = sdata.put_in_rows_and_columns(*charts, per_row=2, with_one_colour_bar="each row")
        """, PAGE_ENDS, """
            {"colour bars": len(bars), "first row low": meshes[0].norm.vmin, "first row high": meshes[1].norm.vmax,
             "second row low": meshes[2].norm.vmin, "second row high": meshes[3].norm.vmax}
        """)), _library("""
            from matplotlib.colors import Normalize
            fig, axes = plt.subplots(2, 2)
            for row, columns in zip(axes, (["drivers", "DriversKilled"], ["front", "rear"])):
                wides = [data.pivot_table(index="year", columns="month_of_year", values=c, aggfunc="mean",
                                          sort=False) for c in columns]
                shared = Normalize()  # one scale for each row: matplotlib finds its ends over the row's charts
                numbers = np.concatenate([w.to_numpy(dtype=float).ravel() for w in wides])
                shared.autoscale(np.ma.masked_invalid(numbers))  # empty cells are not numbers
                for wide, place in zip(wides, row):
                    sns.heatmap(wide, cmap="viridis", norm=shared, cbar=False, ax=place)
                fig.colorbar(row[0].collections[0], ax=list(row))
            ax = axes[0][0]
        """, """
            bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
            meshes = [c for a in fig.axes if a not in bars for c in a.collections
                      if c.__class__.__name__ == "QuadMesh"]
        """, """
            {"colour bars": len(bars), "first row low": meshes[0].norm.vmin, "first row high": meshes[1].norm.vmax,
             "second row low": meshes[2].norm.vmin, "second row high": meshes[3].norm.vmax}
        """), "seaborn heatmaps, one matplotlib Normalize for each row + Figure.colorbar(ax=[the row])",
            tolerance=1e-12, r="""
            list(`first row low` = min(c(drivers, DriversKilled)), `first row high` = max(c(drivers, DriversKilled)),
                 `second row low` = min(c(front, rear)), `second row high` = max(c(front, rear)))
        """, r_tolerance=1e-12, option="with_one_colour_bar="),
        _case(Case, "draw_one_chart_for_each_group_in", "Seatbelts: drivers killed each month before and after the "
              "seat-belt law, one small chart each with one colour bar", "Seatbelts", _ours(_code(SB_HEATMAP, """
            chart.draw_one_chart_for_each_group_in("law", with_one_colour_bar=True)
            # no simplydata word reads the ends of a colour scale or counts the colour bars yet
            fig = chart._render()
            bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
            meshes = [c for a in fig.axes if a not in bars for c in a.collections
                      if c.__class__.__name__ == "QuadMesh"]
            {"small charts": len(meshes), "colour bars": len(bars), "first low": meshes[0].norm.vmin,
             "first high": meshes[0].norm.vmax, "second low": meshes[1].norm.vmin, "second high": meshes[1].norm.vmax}
        """)), _library("""
            from matplotlib.colors import Normalize
            groups = sorted(data["law"].unique())
            fig, axes = plt.subplots(1, len(groups))
            wides = [data[data["law"] == g].pivot_table(index="year", columns="month_of_year",
                                                       values="DriversKilled", aggfunc="mean", sort=False)
                     for g in groups]
            shared = Normalize()  # one scale for the small charts: matplotlib finds its ends over all of them
            numbers = np.concatenate([w.to_numpy(dtype=float).ravel() for w in wides])
            shared.autoscale(np.ma.masked_invalid(numbers))  # empty cells are not numbers
            for wide, place in zip(wides, axes):
                sns.heatmap(wide, cmap="viridis", norm=shared, cbar=False, ax=place)
            fig.colorbar(axes[0].collections[0], ax=list(axes))
            ax = axes[0]
        """, """
            bars = [a for a in fig.axes if getattr(a, "_colorbar", None) is not None]
            meshes = [c for a in fig.axes if a not in bars for c in a.collections
                      if c.__class__.__name__ == "QuadMesh"]
        """, """
            {"small charts": len(meshes), "colour bars": len(bars), "first low": meshes[0].norm.vmin,
             "first high": meshes[0].norm.vmax, "second low": meshes[1].norm.vmin, "second high": meshes[1].norm.vmax}
        """), "seaborn heatmaps on one matplotlib Normalize (autoscale over both groups) + Figure.colorbar(ax=[both])",
            tolerance=1e-12, r="""
            list(`small charts` = length(unique(law)), `first low` = min(DriversKilled),
                 `first high` = max(DriversKilled))
        """, r_tolerance=1e-12, option="with_one_colour_bar="),
    ]


def cases(Case):
    return (_colour_scale_cases(Case) + _heatmap_cases(Case) + _contour_cases(Case) + _lines_cases(Case)
            + _bars_and_errors_cases(Case) + _spectrum_cases(Case) + _more_option_cases(Case))
