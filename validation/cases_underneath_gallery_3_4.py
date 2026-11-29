"""matplotlib gallery, batches 3 and 4: the new chart words and options read back as data on real, published datasets.

As in cases_underneath_gallery_1_2.py, the simplydata side reads what its own chart drew with the simplydata read-back
words (chart.get_numbers_drawn(), chart.get_text_drawn()) and table words. What no simplydata word reads yet (where
an axis line sits, a third y-axis, how big and faint a note is) is read with matplotlib's own getters, and the code
says so. The library side draws the same chart with matplotlib and seaborn and reads it the same way; R gives the
numbers the chart should show (counts, averages), where it is plain base R.

The datasets are those of the study, read from R's datasets package: mtcars, Fisher's iris and Lake Huron. The new
options of the chart types (boxes, histograms, violins, dots, polar charts, pies, patterns) have their cases in
cases_underneath_gallery_3_4_types.py.
"""

from __future__ import annotations

import textwrap

LIBRARY = ("import matplotlib.pyplot as plt\nimport numpy as np\nimport seaborn as sns\n")


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def _case(Case, word, title, dataset, ours, parent, label, tolerance=1e-12, r="", r_tolerance=1e-12, option=""):
    return Case(word, title, dataset, "real data", ours=ours, parent=parent, parent_label=label,
                parent_tolerance=tolerance, r=r, r_tolerance=r_tolerance, option=option)


# where an axis line is drawn, in the numbers of the other axis (read from the line's own transform)
WHERE_LINES = """
    def line_at(ax, side):
        spine = ax.spines[side]
        corner = spine.get_spine_transform().transform([[0.0, 0.0]])
        x, y = ax.transData.inverted().transform(corner)[0]
        return float(x if side == "left" else y)
"""
# a tick's words back to its number: "$1,234.00" -> 1234.0, "40 km" -> 40000.0
TICK_NUMBER = """
    def tick_number(text, start="", end=""):
        prefixes = {"": 1.0, "k": 1e3, "M": 1e6, "m": 1e-3}
        text = text.replace("\\u2212", "-")[len(start):]
        if end and text.endswith(end):
            text = text[: -len(end)]
        number, _, prefix = text.strip().partition(" ")
        return float(number.replace(",", "")) * prefixes[prefix]
"""


def _frame_cases(Case):
    return [
        _case(Case, "put_axes_through_zero", "mtcars: fuel use against weight, both measured from their averages, "
              "with the axis lines through 0", "mtcars", _code(WHERE_LINES, """
            table = sdata.table(data)
            table.add_column("weight", f"wt - {float(table.get_column('wt').find_average())!r}")
            table.add_column("fuel", f"mpg - {float(table.get_column('mpg').find_average())!r}")
            chart = table.start_chart().draw_dots(x="weight", y="fuel")
            chart.put_axes_through_zero(with_arrows=True)
            # the arrow marks are read back as dots too, with no x (or no y) on the data's scale: they sit at the
            # ends of the axis lines
            drawn = chart.get_numbers_drawn().keep_rows_where("kind", is_equal_to="dot").as_list()
            dots = [row for row in drawn if row["x"] == row["x"] and row["y"] == row["y"]]
            # no simplydata word reads where the axis lines are drawn, or the arrow marks, yet
            ax = chart._render().axes[0]
            arrows = [line.get_marker() for line in ax.lines if line.get_marker() in (">", "^")]
            {"dots": len(dots), "left line at x": line_at(ax, "left"), "bottom line at y": line_at(ax, "bottom"),
             "arrows": len(arrows), "weight spread": sum(row["x"] ** 2 for row in dots)}
        """), _code(LIBRARY, WHERE_LINES, """
            data = data.assign(weight=data["wt"] - data["wt"].mean(), fuel=data["mpg"] - data["mpg"].mean())
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="weight", y="fuel", ax=ax)
            ax.spines[["left", "bottom"]].set_position("zero")
            ax.spines[["top", "right"]].set_visible(False)
            ax.plot(1, 0, ">k", transform=ax.get_yaxis_transform(), clip_on=False)
            ax.plot(0, 1, "^k", transform=ax.get_xaxis_transform(), clip_on=False)
            fig.canvas.draw()
            dots = ax.collections[0].get_offsets()
            {"dots": len(dots), "left line at x": line_at(ax, "left"), "bottom line at y": line_at(ax, "bottom"),
             "arrows": sum(line.get_marker() in (">", "^") for line in ax.lines),
             "weight spread": float(np.sum(dots[:, 0] ** 2))}
        """), "matplotlib Spine.set_position(\"zero\") and the \">\" and \"^\" markers of the gallery", tolerance=1e-9,
              r="""
            list(dots = length(wt), `left line at x` = 0, `bottom line at y` = 0,
                 `weight spread` = sum((wt - mean(wt))^2))
        """, r_tolerance=1e-9),
    ]


def _legend_and_axis_cases(Case):
    return [
        _case(Case, "add_to_legend", "iris: petal against sepal length by species, with an entry of one's own for "
              "the source", "iris", """
            chart = sdata.chart(data).draw_dots(x="Sepal.Length", y="Petal.Length", colour="Species")
            chart.add_to_legend("Fisher 1936", colour="black", drawn_as="dot")
            entries = chart.get_text_drawn().keep_rows_where("part", is_equal_to="legend entry").as_list()
            names = [row["text"] for row in entries]
            {"entries": len(names), "own entry last": float(names[-1] == "Fisher 1936"),
             "species entries": len(set(names[:-1]))}
        """, _code(LIBRARY, """
            from matplotlib.lines import Line2D
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="Sepal.Length", y="Petal.Length", hue="Species", ax=ax)
            old = ax.get_legend()
            handles, labels = list(old.legend_handles), [t.get_text() for t in old.get_texts()]
            mark = Line2D([], [], color="black", marker="o", linestyle="none")
            legend = ax.legend(handles + [mark], labels + ["Fisher 1936"], title=old.get_title().get_text())
            names = [t.get_text() for t in legend.get_texts()]
            {"entries": len(names), "own entry last": float(names[-1] == "Fisher 1936"),
             "species entries": len(set(names[:-1]))}
        """), "matplotlib Axes.legend(handles=) with a Line2D marker added", tolerance=0.0, r="""
            list(entries = length(unique(Species)) + 1, `species entries` = length(unique(Species)))
        """, r_tolerance=0.0),
        _case(Case, "add_third_y", "mtcars: fuel use, horsepower and weight by number of cylinders on three y-axes",
              "mtcars", """
            chart = sdata.chart(data).draw_lines(x="cyl", y="mpg")
            chart.add_second_y("hp")
            chart.add_third_y("wt", labelled="Weight (1000 lb)")
            main = chart.get_numbers_drawn().keep_rows_where("panel", is_equal_to=1).as_list()
            # no simplydata word reads which y-axis a line belongs to, or where that axis sits, yet
            fig = chart._render()
            third = [ax for ax in fig.axes if ax.get_ylabel() == "Weight (1000 lb)"][0]
            weights = [float(w) for w in third.lines[0].get_ydata()]
            {"y-axes": len(fig.axes), "third axis at": float(third.spines["right"].get_position()[1]),
             "weight with 4 cylinders": float(weights[0]), "weight with 8 cylinders": float(weights[-1]),
             "points": len(main)}
        """, _code(LIBRARY, """
            fig, ax = plt.subplots()
            sns.lineplot(data, x="cyl", y="mpg", errorbar=None, ax=ax)
            means = data.groupby("cyl")[["hp", "wt"]].mean()
            second = ax.twinx()
            second.plot(means.index, means["hp"])
            third = ax.twinx()
            third.spines["right"].set_position(("axes", 1.2))
            third.plot(means.index, means["wt"])
            weights = np.asarray(third.lines[0].get_ydata(), dtype=float)
            points = len(ax.lines[0].get_xdata()) + len(second.lines[0].get_xdata()) + len(weights)
            {"y-axes": len(fig.axes), "third axis at": third.spines["right"].get_position()[1],
             "weight with 4 cylinders": weights[0], "weight with 8 cylinders": weights[-1], "points": points}
        """), "matplotlib Axes.twinx twice, the third's right spine at (\"axes\", 1.2)", tolerance=1e-12, r="""
            w <- tapply(wt, cyl, mean)
            list(`weight with 4 cylinders` = unname(w[1]), `weight with 8 cylinders` = unname(w[3]))
        """, r_tolerance=1e-12),
    ]


def _tick_and_note_cases(Case):
    return [
        _case(Case, "write_ticks_y_as", "Lake Huron: the level each year, the ticks written with a sign in front",
              "Lake Huron", _code(TICK_NUMBER, """
            chart = sdata.chart(data).draw_lines(x="year", y="level")
            chart.write_ticks_y_as("thousands", with_decimals=2, starting_with="$")
            ticks = chart.get_text_drawn().keep_rows_where("part", is_equal_to="tick y").as_list()
            words = [row["text"] for row in ticks if row["text"]]
            {"ticks": len(words), "all with the sign": float(all(w.startswith("$") for w in words)),
             "tick total": sum(tick_number(w, "$") for w in words)}
        """), _code(LIBRARY, TICK_NUMBER, """
            from matplotlib.ticker import StrMethodFormatter
            fig, ax = plt.subplots()
            sns.lineplot(data, x="year", y="level", errorbar=None, ax=ax)
            ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.2f}"))
            fig.canvas.draw()
            low, high = ax.get_ylim()
            words = [t.get_text() for t, p in zip(ax.get_yticklabels(), ax.get_yticks()) if low <= p <= high]
            {"ticks": len(words), "all with the sign": float(all(w.startswith("$") for w in words)),
             "tick total": sum(tick_number(w, "$") for w in words)}
        """), "matplotlib StrMethodFormatter(\"${x:,.2f}\") (the gallery's \"Dollar ticks\")", tolerance=1e-12,
              option="starting_with="),
        _case(Case, "write_ticks_y_as", "mtcars: displacement in cubic millimetres, the ticks written with k and M "
              "and a unit", "mtcars", _code(TICK_NUMBER, """
            table = sdata.table(data)
            table.add_column("volume", "disp * 16387")
            chart = table.start_chart().draw_dots(x="hp", y="volume")
            chart.write_ticks_y_as("short numbers", ending_with="mm3")
            ticks = chart.get_text_drawn().keep_rows_where("part", is_equal_to="tick y").as_list()
            words = [row["text"] for row in ticks if row["text"]]
            {"ticks": len(words), "all with the unit": float(all(w.endswith("mm3") for w in words)),
             "tick total": sum(tick_number(w, end="mm3") for w in words)}
        """), _code(LIBRARY, TICK_NUMBER, """
            from matplotlib.ticker import EngFormatter
            data = data.assign(volume=data["disp"] * 16387)
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="hp", y="volume", ax=ax)
            ax.yaxis.set_major_formatter(EngFormatter(unit="mm3"))
            fig.canvas.draw()
            low, high = ax.get_ylim()
            words = [t.get_text() for t, p in zip(ax.get_yticklabels(), ax.get_yticks()) if low <= p <= high]
            {"ticks": len(words), "all with the unit": float(all(w.endswith("mm3") for w in words)),
             "tick total": sum(tick_number(w, end="mm3") for w in words)}
        """), "matplotlib EngFormatter(unit=\"mm3\") (the gallery's \"Format ticks using engineering notation\")",
              tolerance=1e-12, option="ending_with="),
        _case(Case, "write_note", "mtcars: fuel use against weight, marked DRAFT across the chart", "mtcars", """
            chart = sdata.chart(data).draw_dots(x="wt", y="mpg").write_note("DRAFT", across_chart=True)
            notes = chart.get_text_drawn().keep_rows_where("part", is_equal_to="note").as_list()
            # no simplydata word reads the size, faintness and angle of a note yet
            mark = [t for t in chart._render().axes[0].texts if t.get_text() == "DRAFT"][0]
            {"notes": len(notes), "size": mark.get_fontsize(), "faintness": mark.get_alpha(),
             "angle": mark.get_rotation(), "across x": mark.get_position()[0], "across y": mark.get_position()[1]}
        """, _code(LIBRARY, """
            fig, ax = plt.subplots()
            sns.scatterplot(data, x="wt", y="mpg", ax=ax)
            mark = ax.text(0.5, 0.5, "DRAFT", transform=ax.transAxes, fontsize=4 * 12, alpha=0.3, rotation=30,
                           ha="center", va="center")
            {"notes": 1, "size": mark.get_fontsize(), "faintness": mark.get_alpha(), "angle": mark.get_rotation(),
             "across x": mark.get_position()[0], "across y": mark.get_position()[1]}
        """), "matplotlib Axes.text(transform=Axes.transAxes, alpha=0.3, rotation=30) (the gallery's \"Text "
              "watermark\")", tolerance=1e-12, option="across_chart="),
    ]


def cases(Case):
    return _frame_cases(Case) + _legend_and_axis_cases(Case) + _tick_and_note_cases(Case)
