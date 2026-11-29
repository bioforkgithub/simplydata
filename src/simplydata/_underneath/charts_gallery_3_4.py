"""matplotlib gallery, batches 3 and 4 (names approved by Manish on 2026-11-29): axis lines and ticks, text and legend,
looks, output and page layout, drawn with matplotlib and seaborn. As in charts.py, the chart's data are compared, not
its pixels. Where what a word or option changes is not among the facts chart_facts() reads (the frame lines, the side
the ticks are on, a second row of tick names, a page laid out with no gaps, a file of several pages), the entry says
what matplotlib does and compares nothing (compare="none"); tests/test_mpl_gallery_batches_3_4.py checks those
against matplotlib's own objects. The new options of the chart types are in charts_gallery_3_4_types.py."""

from . import Entry
from .charts import LOOK

_WEATHER = '''
            import pandas as pd, matplotlib.pyplot as plt, seaborn as sns
            df = pd.read_csv("weather.csv")
            fig, ax = plt.subplots()
'''
_NOT_IN_FACTS = ("Nothing chart_facts() reads changes, so nothing is compared here; "
                 "tests/test_mpl_gallery_batches_3_4.py checks it against matplotlib's own objects.")

ENTRIES = [
    # ------------------------------------------------------------------ the four new words
    Entry(
        word="put_axes_through_zero",
        data="weather",
        ours='''
            table = sdata.get_example("weather")
            table.add_column("from_middle", "month_number - 6.5")
            table.add_column("difference", "temperature - 9")
            chart = table.start_chart()
            chart.draw_lines(x="from_middle", y="difference")
            chart.put_axes_through_zero(with_arrows=True)
        ''',
        code={"seaborn": _WEATHER + '''
            df["from_middle"] = df["month_number"] - 6.5
            df["difference"] = df["temperature"] - 9
            sns.lineplot(df, x="from_middle", y="difference", errorbar=None, ax=ax)
            # put_axes_through_zero(with_arrows=True)
            ax.spines[["left", "bottom"]].set_position("zero")                      # (1)
            ax.spines[["top", "right"]].set_visible(False)
            ax.plot(1, 0, ">k", transform=ax.get_yaxis_transform(), clip_on=False)  # (2)
            ax.plot(0, 1, "^k", transform=ax.get_xaxis_transform(), clip_on=False)
        '''},
        compare="chart",
        check=("lines",),
        choices=("the left line goes through 0 of the x-axis and the bottom line through 0 of the y-axis; the top "
                 "and right lines go. 0 must be on both axes, or it stops and says so.",
                 "with_arrows=True: a \">\" at the right end of the x-axis line and a \"^\" at the top of the y-axis "
                 "line, in the colour of the frame, as the gallery's \"Centered spines with arrows\".",),
        also="It looks for 0 after set_range_x and set_range_y, on the final axes. " + LOOK,
    ),
    Entry(
        word="use_frame_colour",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks")
            chart.use_background_colour("black")
            chart.use_frame_colour("white")
        ''',
        compare="none",
        note="matplotlib's own calls: every Spine.set_color(\"white\"), Axes.tick_params(colors=\"white\") for the "
             "ticks and their numbers, and the x and y labels' set_color(\"white\"), as the gallery's \"Customizing "
             "figure and axes appearance\". " + _NOT_IN_FACTS,
    ),
    Entry(
        word="add_to_legend",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature", colour="city")
            chart.add_to_legend("10 degrees", colour="black")
        ''',
        code={"seaborn": _WEATHER + '''
            from matplotlib.lines import Line2D
            sns.lineplot(df, x="month_number", y="temperature", hue="city", errorbar=None, ax=ax)
            # add_to_legend("10 degrees", colour="black")
            old = ax.get_legend()
            handles, labels = list(old.legend_handles), [t.get_text() for t in old.get_texts()]
            mark = Line2D([], [], color="black")                                    # (1)
            ax.legend(handles + [mark], labels + ["10 degrees"], title=old.get_title().get_text())  # (2)
        '''},
        compare="chart",
        check=("legend",),
        choices=("drawn_as=\"line\" (normal) is a short line in the colour given (matplotlib Line2D); \"dot\" a "
                 "round marker with no line, \"box\" a filled square (Patch); with no colour=, the colour of the "
                 "text.",
                 "the entry goes after the groups, and the legend keeps its name and place; a chart with no legend "
                 "gets one.",),
        also="Each call adds one entry. The legend words (put_legend_at_top ...) then move the whole legend. " + LOOK,
    ),
    Entry(
        word="add_third_y",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature")
            chart.add_second_y("rain")
            chart.add_third_y("wind_speed", labelled="Wind (m/s)")
        ''',
        code={"seaborn": _WEATHER + '''
            sns.lineplot(df, x="month_number", y="temperature", errorbar=None, ax=ax)
            means = df.groupby("month_number")[["rain", "wind_speed"]].mean()
            second = ax.twinx()
            second.plot(means.index, means["rain"], color="#E69F00")
            second.set_ylabel("rain")
            # add_third_y("wind_speed", labelled="Wind (m/s)")
            third = ax.twinx()
            third.spines["right"].set_position(("axes", 1.2))                       # (2)
            third.plot(means.index, means["wind_speed"], color="#009E73")           # (1)
            third.set_ylabel("Wind (m/s)")
        '''},
        compare="chart",
        check=("every_panel",),
        choices=("the average of the column at each x, as add_second_y draws a line.",
                 "its axis line sits 0.2 of the chart's width right of the chart (matplotlib "
                 "Spine.set_position((\"axes\", 1.2))), in a colour neither of the other two uses.",),
        also="It comes after add_second_y, whatever order the two are written in; one legend holds all three. " + LOOK,
    ),
    # ------------------------------------------------------------------ options of words that exist
    Entry(
        word="hide_frame",
        option="move_out=",
        ours='''
            chart = sdata.chart(sdata.get_example("marks"))
            chart.draw_dots(x="hours", y="marks")
            chart.hide_frame("top", "right", move_out=10)
        ''',
        compare="none",
        note="matplotlib's own calls: Spine.set_visible(False) for the sides named (with their ticks, tick_params), "
             "and Spine.set_position((\"outward\", 10)) for the lines that stay, as seaborn despine(offset=10) and "
             "the gallery's \"Dropped spines\". " + _NOT_IN_FACTS,
    ),
    Entry(
        word="put_ticks_x",
        option="labels_between=",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature")
            chart.put_ticks_x(every=3, labels_between=True)
        ''',
        compare="none",
        note="matplotlib's own pieces, as the gallery's \"Centered ticklabels\": the main ticks keep their marks "
             "with a NullFormatter, and small ticks (FixedLocator at the middle of each stretch, with length 0) carry "
             "the names the main ticks had (FixedFormatter). " + _NOT_IN_FACTS,
    ),
    Entry(
        word="put_ticks_x",
        option="where=",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="temperature")
            chart.put_ticks_x(1, 4, 7, 10, labels=["Jan", "Apr", "Jul", "Oct"], where="top")
        ''',
        compare="none",
        note="matplotlib's own call: Axes.tick_params(top=True, labeltop=True, bottom=False, labelbottom=False), "
             "with the top line of the frame shown; after add_second_x, Axes.set_xticks on the top scale instead. "
             + _NOT_IN_FACTS,
    ),
    Entry(
        word="put_ticks_x",
        option="grouped_by=",
        ours='''
            table = sdata.get_example("weather")
            table.keep_rows_where("city", is_equal_to="Sunnyvale")
            table.add_column("season", "month_number // 4")
            chart = table.start_chart()
            chart.draw_bars(x="month", y="rain")
            chart.put_ticks_x(grouped_by="season")
        ''',
        compare="none",
        note="matplotlib's own pieces, as the gallery's \"Multilevel (nested) ticks\": Axes.secondary_xaxis(0) with "
             "the group names at the middle of each group (tick length 0, set further out), and a second one with "
             "long ticks between the groups. " + _NOT_IN_FACTS,
    ),
    Entry(
        word="write_ticks_y_as",
        option="starting_with=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="rain")
            chart.write_ticks_y_as("thousands", with_decimals=2, starting_with="$")
        ''',
        code={"seaborn": _WEATHER + '''
            from matplotlib.ticker import StrMethodFormatter
            sns.lineplot(df, x="month_number", y="rain", errorbar=None, ax=ax)
            # write_ticks_y_as("thousands", with_decimals=2, starting_with="$")
            ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.2f}"))
        '''},
        compare="chart",
        check=("ticks",),
        also="ending_with= writes the text after every number in the same way. " + LOOK,
    ),
    Entry(
        word="write_ticks_y_as",
        option="ending_with=",
        data="weather",
        ours='''
            table = sdata.get_example("weather")
            table.add_column("rain_um", "rain * 1000")
            chart = table.start_chart()
            chart.draw_lines(x="month_number", y="rain_um")
            chart.write_ticks_y_as("short numbers", ending_with="m")
        ''',
        code={"seaborn": _WEATHER + '''
            from matplotlib.ticker import EngFormatter
            df["rain_um"] = df["rain"] * 1000
            sns.lineplot(df, x="month_number", y="rain_um", errorbar=None, ax=ax)
            # write_ticks_y_as("short numbers", ending_with="m")
            ax.yaxis.set_major_formatter(EngFormatter(unit="m"))
        '''},
        compare="chart",
        check=("ticks",),
        also="With \"short numbers\" the text after the number is the unit, after k, M ... (40 km). " + LOOK,
    ),
    Entry(
        word="write_title_on_top",
        option="where=",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="rain")
            chart.write_title_on_top("Rain", where="left")
        ''',
        compare="none",
        note="matplotlib's own call: Axes.set_title(\"Rain\", loc=\"left\") (Figure.suptitle(x=, ha=) on a chart of "
             "several panels or a page). " + _NOT_IN_FACTS,
    ),
    Entry(
        word="label_x",
        option="where=",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="rain")
            chart.label_x("Month", where="right")
        ''',
        compare="none",
        note="matplotlib's own call: Axes.set_xlabel(\"Month\", loc=\"right\") (Figure.supxlabel(x=, ha=) on a chart "
             "of several panels or a page). " + _NOT_IN_FACTS,
    ),
    Entry(
        word="write_note",
        option="across_chart=",
        data="weather",
        ours='''
            chart = sdata.chart(sdata.get_example("weather"))
            chart.draw_lines(x="month_number", y="rain")
            chart.write_note("DRAFT", across_chart=True)
        ''',
        code={"seaborn": _WEATHER + '''
            sns.lineplot(df, x="month_number", y="rain", errorbar=None, ax=ax)
            # write_note("DRAFT", across_chart=True)
            ax.text(0.5, 0.5, "DRAFT", transform=ax.transAxes, fontsize=4 * 12, alpha=0.3, rotation=30,   # (1)
                    ha="center", va="center", zorder=6)
        '''},
        compare="chart",
        check=("texts", "text_places"),
        choices=("4 times the font size (48 points in the paper look), 0.3 of full colour, turned 30 degrees, in the "
                 "middle of the plot area (matplotlib Axes.text with transform=Axes.transAxes), over the marks.",),
        also="It takes no place (x=, y=, where=) and no arrow or frame. " + LOOK,
    ),
    Entry(
        word="sdata.put_one_above_other",
        option="with_close_up_lines=",
        ours='''
            weather = sdata.get_example("weather")
            year = sdata.chart(weather).draw_lines(x="month_number", y="temperature")
            summer = sdata.chart(weather).draw_lines(x="month_number", y="temperature").set_range_x(5, 8)
            sdata.put_one_above_other(year, summer, with_close_up_lines=True)
        ''',
        compare="none",
        note="matplotlib's own pieces, as the gallery's \"Axes zoom effect\": mpl_toolkits.axes_grid1.inset_locator "
             "BboxPatch shades the close-up's x range on the chart above (a TransformedBbox of that range in the x "
             "axis's own transform), and two BboxConnector lines join its ends to the corners of the close-up. "
             + _NOT_IN_FACTS,
    ),
    Entry(
        word="sdata.put_one_above_other",
        option="with_no_gaps=",
        ours='''
            weather = sdata.get_example("weather")
            rain = sdata.chart(weather).draw_lines(x="month_number", y="rain")
            wind = sdata.chart(weather).draw_lines(x="month_number", y="wind_speed")
            sdata.put_one_above_other(rain, wind, same_x=True, with_no_gaps=True)
        ''',
        compare="none",
        note="matplotlib's constrained layout with no room between the charts (set(w_pad=0, h_pad=0, wspace=0, "
             "hspace=0)), as the gallery's \"Adjacent subplots\" (hspace=0); the upper charts' x numbers and names go "
             "and their tick marks point inwards. " + _NOT_IN_FACTS,
    ),
    Entry(
        word="save",
        option="with_more_pages=",
        ours='''
            weather = sdata.get_example("weather")
            rain = sdata.chart(weather).draw_lines(x="month_number", y="rain")
            wind = sdata.chart(weather).draw_lines(x="month_number", y="wind_speed")
            rain.save("report.pdf", with_more_pages=[wind])
        ''',
        compare="none",
        note="matplotlib's own call: backend_pdf.PdfPages, and Figure.savefig into it once for each chart, as the "
             "gallery's \"Multipage PDF\". A file holds no chart, so nothing is compared here; "
             "tests/test_mpl_gallery_batches_3_4.py counts the pages.",
    ),
]
