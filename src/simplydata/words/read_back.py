"""Reading a chart back, and taking a step back (charts phase, batch 1, approved by Manish 2026-11-25).

chart.get_text_drawn(), chart.get_scales_drawn() and chart.get_size() read what matplotlib drew, as
chart.get_numbers_drawn() does (simplydata._read_back, simplydata._numbers_drawn): nothing is worked out again.
chart.undo() takes the last word back, as table.undo() does on a table. chart.as_matplotlib() (charts finishing,
approved by Manish 2026-11-27) gives the matplotlib Figure, for the jobs left to matplotlib. Pages of charts have
these words too.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._errors import friendly
from .._typing import _Same
from .._units import PER_INCH, check_unit

if TYPE_CHECKING:
    from ..table.table import Table

# the resolution chart.save() uses unless resolution= is given
SAVE_RESOLUTION = 300


class ReadBackWords:
    def _what_it_is(self) -> str:
        return "page" if hasattr(self, "_charts") else "chart"

    def _drawn_figure(self):
        from .. import _style

        fig = self._render()
        return fig, _style.context(self._settings)

    @friendly
    def get_text_drawn(self) -> "Table":
        """A table of every piece of text the chart drew. text = chart.get_text_drawn()
        (with chart.draw_dots(x="hours", y="marks", colour="class") on sdata.get_example("marks"))

        One row per piece of text, read back from what matplotlib drew:
          panel   the chart number from 0, as in get_numbers_drawn() (empty: the whole chart or page)
          part    "title", "page title", "x label", "y label", "second y label", "z label", "legend title",
                  "legend entry", "colour bar label", "note", "caption", "panel letter", "tick x", "tick y",
                  "tick second y", "number on bar" or "name on dot"
          text    the words as drawn
          where   for a legend, its place ("inside top left", "bottom" ...); for a note, its place
                  ("top left") or the x, y it was written at
        Read one part with table words: text.keep_rows_where("part", is_equal_to="title").
        """
        from .._read_back import text_drawn, text_summary
        from ..table.table import table

        fig, look = self._drawn_figure()
        with look:
            frame = text_drawn(fig)
        print(text_summary(frame))
        return table(frame)

    @friendly
    def get_scales_drawn(self) -> "Table":
        """A table of the scales the chart drew: x, y and colour. scales = chart.get_scales_drawn()
        (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        One row per chart and scale, read back from what matplotlib drew:
          panel        the chart number from 0, as in get_numbers_drawn()
          scale        "x", "y", "second y", "second x", "z" or "colour"
          name         the axis name (or the colour bar's)
          low, high    the ends of the range shown (dates on a date axis)
          kind         "numbers", "log", "dates", "groups", "log through zero", "steps" (a colour scale cut
                       into steps), "angle" (the angles of a round chart, in its own turn: degrees, or the
                       turn of draw_polar(full_turn=)) ...
          flipped      True when the axis runs from high to low (flip_x, flip_y)
          ticks        where the ticks are, and tick words: what is written there
          shared with  the other charts with the same scale over the same range
          colours      the colour map of a colour scale ("viridis"), and middle: its middle (middle=0)
        After chart.use_log_scale_y(), scales.get_cell_at(row=2, column="kind") gives "log".
        """
        from .._read_back import scales_drawn, scales_summary
        from ..table.table import table

        fig, look = self._drawn_figure()
        with look:
            frame = scales_drawn(fig)
        print(scales_summary(frame))
        return table(frame)

    @friendly
    def get_look_drawn(self) -> "Table":
        """A table of the look the chart drew: colours, frame, shape, spacing and each layer's look.
        look = chart.get_look_drawn() (with chart.draw_dots(x="hours", y="marks") on sdata.get_example("marks"))

        One row per part and look, read back from what matplotlib drew (its own getters), as get_text_drawn() and
        get_scales_drawn() read theirs:
          panel   the chart number from 0, as in get_numbers_drawn() (empty: the whole page)
          part    "page", "chart", "x", "y", "z" (an axis), or "layer 1 (dots)", "layer 2 (line)" ...
          look    "background colour", "frame", "border round page colour", "border round page thickness",
                  "grid under marks", "shape", "space around data"; for each layer "transparency", "drawing
                  order" (higher is drawn on top), "shown", "edge" (a line round the letters or marks), "marks as
                  picture", "hand drawn"; on a round chart "angle starts at" and "distance numbers at angle" (in
                  the chart's own turn), "angle goes" (clockwise or anticlockwise), "hole" (the empty share of
                  the radius) and "distance flipped"
          value   what matplotlib gives (a colour as its code, such as "#fffff0")
        Read one look with table words: look.keep_rows_where("look", is_equal_to="background colour").
        """
        from .._read_back import looks_drawn, looks_summary
        from ..table.table import table

        fig, look = self._drawn_figure()
        with look:
            frame = looks_drawn(fig)
        print(looks_summary(frame))
        return table(frame)

    @friendly
    def get_size(self, unit="inches") -> tuple[float, float]:
        """The size of the saved chart as (width, height). chart.get_size(unit="cm")

        unit= is "inches" (normal, as set_size), "cm", "mm" or "pixels". It is the size chart.save() writes at
        its normal resolution (300 dots per inch): exactly the size set_size() asked for, or, without set_size,
        the page trimmed to what is drawn. For a page of charts it is the size of the page.
        """
        unit = check_unit(unit, "get_size")
        width, height = self._saved_pixels(SAVE_RESOLUTION)  # what save() writes, read from the picture itself
        if unit != "pixels":
            width, height = width / SAVE_RESOLUTION * PER_INCH[unit], height / SAVE_RESOLUTION * PER_INCH[unit]
        width, height = round(float(width), 4), round(float(height), 4)
        print(f"The {self._what_it_is()} is {width:g} x {height:g} {unit} (saved at {SAVE_RESOLUTION} dots per inch).")
        return width, height

    @friendly
    def as_matplotlib(self):
        """Give back the chart as a plain matplotlib Figure, for matplotlib code. fig = chart.as_matplotlib()

        Only needed for a job no simplydata word does: simplydata words never need it. The Figure holds the
        charts as matplotlib Axes in fig.axes: ax = fig.axes[0] is the (first) chart. A second y-axis, a colour
        bar, a chart put inside and the other charts of a page come after it in fig.axes. Then use any
        matplotlib method, such as ax.annotate(...), and save with fig.savefig("chart.png", dpi=300).

        It is a copy, as table.as_pandas() and numbers.as_numpy() are: changing fig does not change the chart,
        and later words on the chart do not change fig (chart.save() saves the chart without your matplotlib
        changes). It is always the matplotlib Figure, also for a chart you save as a web page
        (chart.save("chart.html") or show_in_web_page(), which plotly draws from this same picture), and for an
        animation it is the last frame. fig.savefig uses matplotlib's own settings; chart.save() also trims the
        picture to what is drawn and keeps the text as text in .pdf, .eps and .svg files. In Jupyter, put fig
        on the last line of a cell to see it.
        """
        object.__setattr__(self, "_cache", None)  # draw a new Figure, so the chart and fig never share one
        fig = self._render()
        object.__setattr__(self, "_cache", None)
        return fig

    @friendly
    def draw_onto(self: _Same, ax) -> _Same:
        """Draw the chart on a matplotlib Axes you made (the opposite of as_matplotlib). chart.draw_onto(left)

        figure, (left, right) = matplotlib.pyplot.subplots(1, 2), then chart.draw_onto(left) draws the chart in the
        left panel of your figure, as seaborn's ax= does (as matplotlib plt.sca(ax) and then drawing). The figure is
        yours: its size, layout, legend room and saving (figure.savefig) are matplotlib's. Words that need a
        figure of the chart's own (set_size, draw_one_chart_for_each_group_in, draw_side_histograms, add_third_y,
        break_between_y, animate, draw_border_round_page) stop with advice; a round or 3D chart needs an Axes made with projection="polar"
        or "3d".
        """
        from .mpl_gaps import draw_onto

        return draw_onto(self, ax)

    @friendly
    def undo(self: _Same) -> _Same:
        """Take the last step back; redo() puts it back again. chart.undo()

        Undo takes back what the last line of code changed (see show_steps()); redo() is its opposite, as in
        every editor: chart.redo(). A new step after undo() starts afresh, so then there is nothing to redo.
        """
        from .._redo import undo_with_redo

        return undo_with_redo(self, ('_steps', '_settings'), lambda: ReadBackWords._undo_now(self))

    @friendly
    def redo(self: _Same) -> _Same:
        """Put back the step the last undo() took back (reflex names #21, approved by Manish 2026-12-02). chart.redo()

        As in every editor: chart.undo() then chart.redo() gives the state before undo() again. After
        undo() a new step starts afresh: then redo() says there is nothing to redo.
        """
        from .._redo import redo

        object.__setattr__(self, "_shown_in_cell", None)  # as undo()
        return redo(self, ('_steps', '_settings'), "chart")

    def _undo_now(self):  # the undo itself; undo() above remembers what redo() needs
        """Take the last step back. chart.undo()

        The last word you used on the chart is taken back, whatever it changed (a layer, a title, the style,
        the size), as table.undo() does on a table. Use it again to go back further.
        """
        history = self.__dict__.get("_history") or []
        if not history:
            print(f"Nothing to undo: this {self._what_it_is()} has no steps yet.")
            return self
        _, what, steps, settings = history.pop()
        object.__setattr__(self, "_steps", steps)
        object.__setattr__(self, "_settings", settings)
        object.__setattr__(self, "_cache", None)
        object.__setattr__(self, "_shown_in_cell", None)  # after show(): the end of the cell shows it again
        shown = what if what.startswith("a ") else f"{self._what_it_is()}.{what}()"
        print(f"Undone: {shown}")
        return self
