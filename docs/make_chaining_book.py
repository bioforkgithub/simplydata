"""Chaining commands with simplydata: the one source of the notebook and the PDF.

The chains and the words round them are here; the outputs are not. They come from running the notebook."""

from simplydata import __version__

TITLE = "Chaining commands with simplydata"
INTRO = ("A chain is a sentence made of commands. Each word does one job and hands its result to the next, so you read "
         "the code from top to bottom, in the order things happen.")
HOW_TO_READ = [
    "The interesting part is what you do **not** see. One chain can start in a table package, pass through a statistics "
    "package and end in a chart package. simplydata carries the result from one to the next. The line **Working "
    "underneath** names the packages that simplydata really called, recorded while the chain ran.",
    "Every table here is a small, made-up practice table that comes with simplydata, so you can run each chain as it "
    "stands. Every output is what simplydata really printed or drew."]

SECTIONS = [
("From a table to a summary to a chart", "Short chains first: two or three words are often enough.", [
 dict(job="Which city gets the most rain?", code='''
(
    sdata.get_example("weather")
    .find_total_of("rain", for_each_group_in="city")
    .sort_by("rain", biggest_first=True)
)''', read="Two words, two jobs: add up the rain for each city, then put the wettest first. Rainbridge gets more than four times the rain of Sunnyvale."),
 dict(job="How do the classes compare in science?", code='''
(
    sdata.get_example("marks")
    .keep_rows_where("subject", is_equal_to="Science")
    .find_average_of("marks", for_each_group_in="class")
    .start_chart()
    .draw_bars(x="class", y="marks")
    .write_numbers_on_bars(with_decimals=1)
    .write_title_on_top("Average science marks in each class")
)''', read="The word `start_chart()` is the bridge: before it you work on a table, after it on a picture. Class A has the highest average, 79.2. With 6 students in each class, a gap like this can still be chance; chain 10 tests it."),
 dict(job="How do sales change from month to month?", code='''
(
    sdata.get_example("shop")
    .fill_empty_cells_in("sales", with_the="median", for_each_group_in="shop")
    .find_total_of("sales", for_each_group_in=["shop", "date"], every="month")
    .start_chart()
    .draw_lines(x="date", y="sales", colour="shop")
    .label_y("Sales in the month")
    .write_title_on_top("Monthly sales of two shops")
)''', read="Ten empty cells were filled with the median of their own shop, so the totals are partly a guess, and simplydata says so. Both shops dip in February, which is also the shortest month."),
 dict(job="Is it always the same shop that earns more per customer?", code='''
(
    sdata.get_example("shop")
    .remove_rows_with_empty_cells_in(["sales", "customers"])
    .add_column("sales_per_customer", "sales / customers")
    .find_average_of("sales_per_customer", for_each_group_in=["shop", "date"], every="month")
    .round_numbers_in("sales_per_customer", with_decimals=2)
)''', read='Yes. Northgate earns more per customer in every one of the three months: about 7.0 against 6.7. This time the days with an empty cell are left out, not filled.'),
]),
("Clean, reshape and join", "Real tables arrive in the wrong shape. These chains put them right on the way.", [
 dict(job="Who is much better at science than at maths?", code='''
(
    sdata.get_example("marks")
    .keep_columns("name", "subject", "marks")
    .spread_into_columns(names_from="subject", values_from="marks")
    .add_column("gap", "Science - Maths")
    .sort_by("gap", biggest_first=True)
    .keep_first_rows(5)
)''', read="The table starts with three rows for each student and ends with one, because `spread_into_columns` gives each subject its own column. Ivan has the biggest gap: 42 marks."),
 dict(job="Does pain go down over the weeks?", code='''
(
    sdata.get_example("clinic")
    .gather_into_rows(["pain_week_0", "pain_week_4", "pain_week_8"],
                      names_to="week", values_to="pain")
    .replace_text_in("week", "pain_week_", with_value="week ")
    .find_average_of("pain", for_each_group_in=["ward", "week"])
    .start_chart()
    .draw_lines(x="week", y="pain", colour="ward")
    .write_title_on_top("Average pain in two wards")
)''', read="`gather_into_rows` is the opposite of the last chain: three columns become one long column, which is the shape a line chart needs. Average pain falls in both wards. The axis does not start at 0, so look at the numbers as well as the slope."),
 dict(job="Who is furthest above the average of their own class?", code='''
averages = (
    sdata.get_example("marks")
    .find_average_of("marks", for_each_group_in="class")
    .rename_column("marks", to="class_average")
)
(
    sdata.get_example("marks")
    .join_with(averages, using="class")
    .add_column("above_class", "marks - class_average")
    .sort_by("above_class", biggest_first=True)
    .keep_columns("name", "class", "subject", "marks", "class_average", "above_class")
    .round_numbers_in(["class_average", "above_class"], with_decimals=1)
    .keep_first_rows(3)
)''', read="One chain makes a small table of averages; the second joins it back to every student. Mia's 87 is not the highest mark, but it is the furthest above its class, 28.4 marks."),
]),
("From a table to a statistical test to a chart", "A test is one more word in the chain. simplydata says what the result means, and what it does not mean.", [
 dict(job="Do students who study longer get higher marks?", code='''
(
    sdata.get_example("school")
    .keep_rows_where("hours", is_above=1)
    .find_correlation_between("hours", "marks")
)''', read="Yes, in this table: r = 0.61 is a strong link. It does not say that the hours cause the marks. The last line is the plain number, so you can use it in your own code. The first word leaves out the two students who study an hour or less, to show that a test can follow any other word; with all 180 students r is 0.62. The test treats every student as separate, but students of one school are often alike, so the range may be a little too narrow."),
 dict(job="What goes with higher marks, hours or breakfast?", code='''
(
    sdata.get_example("school")
    .explain("marks", using=["hours", "breakfast"])
    .remove_rows_where("term", is_equal_to="(intercept)")
    .start_chart()
    .draw_forest_plot(x="estimate", y="term")
    .write_title_on_top("What goes with higher marks")
)''', read="Each dot is an effect and each bar its 95 % confidence interval. Neither bar touches the line at 0. One more hour goes with about 2.8 more marks; breakfast goes with about 3.2, but its bar is much wider, so we know that number less well. The two have different units, marks for one more hour and marks for breakfast or not, so do not compare their sizes. The students come from 12 schools; `grouped_by=\"school\"` in `explain` takes that into account."),
 dict(job="Which classes really differ in science?", code='''
(
    sdata.get_example("marks")
    .keep_rows_where("subject", is_equal_to="Science")
    .compare_each_pair_of("marks", for_each_group_in="class")
    .add_column("pair", by_joining_text=["group 1", "group 2"], separator=" and ")
    .start_chart()
    .draw_forest_plot(x="difference", y="pair")
    .write_title_on_top("Differences between classes in science")
)''', read="This is the test that chain 2 asked for. All three bars cross 0, so these 18 students cannot show which classes differ. That is not proof that the classes are the same."),
 dict(job="How close are the predicted marks to the real ones?", code='''
(
    sdata.get_example("school")
    .add_predicted_column("marks", using=["hours", "breakfast"])
    .start_chart()
    .draw_dots(x="predicted marks", y="marks", colour="breakfast")
    .draw_line_with_slope(1, through=[0, 0])
    .write_title_on_top("Predicted and real marks")
)''', read="The model's predictions become a new column, and the chart uses it like any other. A dot on the line is a perfect prediction. Most dots lie some way off it: hours and breakfast explain only about 40 % of the differences in marks."),
 dict(job="Is a museum growing, once the seasons are taken out?", code='''
(
    sdata.get_example("visitors")
    .add_trend_and_season("visitors", sorted_by="month", repeats_every="year",
                          for_each_group_in="museum")
    .start_chart()
    .draw_lines(x="month", y="visitors_trend", colour="museum")
    .label_y("Visitors in a month, seasons taken out")
    .write_title_on_top("Both museums are growing")
)''', read="Summer is always busier, which hides the slow change. With the seasons taken out, Harbour Museum goes from about 1,200 to about 2,250 visitors a month, and Hill Gallery from about 650 to about 1,010."),
 dict(job="Do patients on the new medicine live longer?", code='''
(
    sdata.get_example("trial")
    .start_chart()
    .draw_survival_curves(time="days", event="died", colour="treatment")
    .write_title_on_top("Survival on two treatments")
)''', read="Each step down is a death; each small mark is a patient who was still alive when last seen. The new medicine's line is higher, but that can be chance: `compare_survival` on the same table gives p = 0.22."),
]),
("From plain numbers and grids to tables and charts", "A chain can also start from a list of numbers, or turn a column into a grid.", [
 dict(job="How far does each number lie from the average?", code='''
(
    sdata.number_list(12, 15, 11, 14, 95, 13, 12)
    .turn_into_z_scores()
    .round_to(2)
)''', read="A z-score counts standard deviations from the average. 95 stands out at 2.27; the others are all a little below 0, because the 95 pulls the average up."),
 dict(job="What rhythms hide in a noisy signal?", code='''
(
    sdata.get_example("sensor")
    .get_column("signal")
    .find_spectrum(time_step=0.005)
    .start_chart()
    .draw_lines(x="frequency", y="power")
    .set_range_x(0, 60)
    .write_title_on_top("The rhythms inside the signal")
)''', read="The chain goes from a table to a list of numbers, back to a table, and then to a chart. The tallest peak is at 5 cycles per unit of time, with smaller ones at 20 and 50."),
 dict(job="Where are the hills on the island?", code='''
(
    sdata.get_example("island")
    .get_column("height")
    .make_number_grid(columns=15)
    .start_chart()
    .draw_heatmap()
    .write_title_on_top("Heights on the island")
)''', read="225 heights in one long column become a grid of 15 by 15, and the grid becomes a picture. Darker red is higher: there is one main hill and a lower one. Each row is one step further east and each column one step further north, so the picture is turned if you compare it with a real map; `draw_contour(x=\"east\", y=\"north\", z=\"height\")` on the table draws the map with north at the top."),
]),
("The same words on the fast engine", "For big tables, `fast=True` hands the table work to Polars instead of pandas. The words stay the same.", [
 dict(job="When did the nitrate in the river drop?", code='''
(
    sdata.table(sdata.get_example("river"), fast=True)
    .find_average_of("nitrate", for_each_group_in=["station", "date"], every="month")
    .start_chart()
    .draw_lines(x="date", y="nitrate", colour="station")
    .write_title_on_top("Nitrate at two river stations")
)''', read="Only the first line is different. Nitrate at Station B falls suddenly in spring 2025, while Station A stays about level."),
 dict(job="Does the link between hours and marks hold on the fast engine?", code='''
(
    sdata.table(sdata.get_example("school"), fast=True)
    .keep_rows_where("hours", is_above=1)
    .find_correlation_between("hours", "marks")
)''', read="Chain 8 again, now with Polars holding the table: the same r and the same p-value."),
]),
("When a chain cannot work, it tells you what to do", "Some chains make no sense. simplydata stops at the word that does not fit and says how to go on.", [
 dict(job="A line fitted to bars", stops=True, code='''
(
    sdata.get_example("marks")
    .start_chart()
    .draw_bars(x="class", y="marks")
    .fit_line()
)''', read="A line needs dots to run through. The advice is a line of code you can copy."),
 dict(job="A column that is no longer there", stops=True, code='''
(
    sdata.get_example("marks")
    .find_average_of("marks", for_each_group_in="class")
    .find_correlation_between("marks", "hours")
)''', read="After the average, the table has one row for each class, and `hours` is gone. The message lists the columns you still have. Find the correlation first, or start again from the full table."),
]),
("The long one: from a messy lab table to a finished chart", "Three messy tables from a made-up fjord cruise: the lab results, the samples and the stations. The question: is there less of the resistance gene sul1 further from the waste-water outfall?", [
 dict(job="Clean three tables, join them and draw the answer", code='''
samples = (
    sdata.get_example("fjord_samples")
    .remove_extra_spaces_in("station")
    .turn_into_standard_characters("station")
    .replace_text_in("station", "st.", with_value="St.")
    .keep_columns("sample_id", "station", "depth_m")
)
stations = (
    sdata.get_example("fjord_stations")
    .clean_column_names()
    .keep_columns("station", "fjord", "distance_to_outfall_km")
)
(
    sdata.get_example("fjord_lab")
    .keep_rows_where("gene", is_equal_to="sul1")
    .remove_duplicate_rows()
    .remove_rows_where("copies_per_ml", is_equal_to="<LOD")
    .turn_into_numbers("copies_per_ml")
    .turn_into_numbers("sample_id")
    .join_with(samples, using="sample_id")
    .join_with(stations, using="station")
    .find_median_of("copies_per_ml", for_each_group_in=["station", "fjord", "distance_to_outfall_km"])
    .sort_by("distance_to_outfall_km")
    .start_chart()
    .draw_dots(x="distance_to_outfall_km", y="copies_per_ml", colour="fjord", size=10)
    .use_log_scale_y()
    .label_x("Distance to the outfall (km)")
    .label_y("Median copies of sul1 per ml")
    .write_title_on_top("Less sul1 further from the outfall")
)''', read='Copies of sul1 fall from about 9,800 per ml at 0.4 km to about 110 at 9.4 km. The scale on the left is a log scale: each step up is ten times more. One warning: the six results below the detection limit (<LOD) were left out, and they include every result from St.8, the furthest station, which is why it is missing here. The real fall is, if anything, steeper.'),
]),
("Chains that pass through R", "R has thousands of statistics packages. These chains send the table to R, bring the answer back and draw it, without a line of R code. They need R on your computer.", [
 dict(job="What dose halves the effect?", r=True, code='''
(
    sdata.get_example("toxicity")
    .keep_rows_where("chemical", is_equal_to="A")
    .start_chart()
    .draw_dots(x="concentration", y="root_length")
    .fit_dose_response()
    .write_title_on_top("Roots grow less as the dose goes up")
)''', read='The curve starts near 42 and falls towards 4. The ED50, the dose for half of that fall, is 3.92, and the data fit any value from 3.11 to 4.73.'),
 dict(job="What do thirteen vaccine studies say together?", r=True, code='''
(
    sdata.get_example("bcg")
    .combine_studies(names="trial", events=["tb_vaccinated", "tb_unvaccinated"],
                     out_of=["vaccinated", "unvaccinated"])
    .start_chart()
    .draw_forest_plot(x="estimate", y="study")
    .write_title_on_top("Risk of tuberculosis, vaccinated against not")
)''', read='Left of the dashed line means fewer cases with the vaccine. The diamond is the combined answer: about half the risk (risk ratio 0.47, 95 % CI 0.36 to 0.62). The studies differ a lot, so the last bar, where a new study could land, is wide and crosses 1. These numbers are made up: only the columns copy a real review of BCG vaccine trials (see DATA_LICENSES.md on the GitHub page), so do not quote 0.47 as evidence about the vaccine.'),
 dict(job="Do sites have their own mix of resistance genes?", r=True, code='''
(
    sdata.get_example("resistome")
    .add_nmds(columns=["blaTEM", "blaCTXM", "blaOXA48", "sul1", "sul2", "tetA",
                       "tetM", "qnrS", "ermB", "aadA", "mphA"],
              measure="aitchison")
    .start_chart()
    .draw_dots(x="NMDS1", y="NMDS2", colour="site")
    .write_title_on_top("Samples with a similar gene mix lie close together")
)''', read='Each dot is one sample, placed by its mix of the 11 genes that were found in every sample. Hospital samples lie on the left and fjord sediment on the right, with the treatment plant and the harbour between them. The axes have no units; only the distances between dots matter, and with a stress of 0.117 only the big picture counts, not the small details.'),
]),
]

NOTES = [
 ("A chain can change the table it starts from.", "If you want to keep the original, start with `table.make_copy()`. To take back the last step, use `table.undo()`."),
 ("One word on each line.", "Put the whole chain in round brackets, as here, and Python lets you give each word its own line. You can then switch off one step by putting # in front of it."),
 ("Stop anywhere.", "Take away the last lines and run the chain again to see what the table looks like at that point."),
]
FOOT = f"Made with simplydata {__version__}. All practice tables are made up. Install: `pip install simplydata`. Code, manual and statistics book: github.com/bioforkgithub/simplydata"

# ---------------------------------------------------------------------------------------------------------------
# Building. Nothing below holds results: every output comes from running the notebook.
#   make_chaining_book.py run     runs the notebook top to bottom and saves it with its outputs
#   make_chaining_book.py page    turns that same notebook into the HTML page; print that page to PDF from a browser
# Needs Python 3.12 or newer, nbformat, nbclient and ipykernel; chains 22 to 24 need R (simplydata[r]).
import base64, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("CHAINING_OUT", os.path.join(HERE, "chaining"))
NOTEBOOK, PAGE = (os.path.join(OUT, "chaining_commands." + e) for e in ("ipynb", "html"))
NAMES = {"pandas": "pandas", "polars": "Polars", "numpy": "NumPy", "scipy": "SciPy", "matplotlib": "matplotlib",
         "seaborn": "seaborn", "narwhals": "narwhals", "statsmodels": "statsmodels", "R": "R"}


def words_in(code):
    """How many words the last chain of the code joins, get_example() and table() aside."""
    import ast
    node, n = ast.parse(code.strip()).body[-1].value, 0
    while isinstance(node, ast.Call) and not isinstance(node.func.value, ast.Name):
        node, n = node.func.value, n + 1
    return n


def code_of(c):
    """The code cell of one chain; a chain that stops on purpose prints its advice."""
    code = c["code"].strip()
    if c.get("stops"):
        code = "try:\n" + "\n".join("    " + l for l in code.splitlines()) + "\nexcept Exception as advice:\n    print(advice)"
    return code


def cells():
    import nbformat
    new = nbformat.v4
    book = new.new_notebook(metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                      "language_info": {"name": "python"}})
    add = book.cells.append
    add(new.new_markdown_cell(f"# {TITLE}\n\n{INTRO}\n\n" + "\n\n".join(HOW_TO_READ)))
    add(new.new_code_cell(f'%pip install -q "simplydata>={__version__}"'))
    add(new.new_code_cell("import simplydata as sdata"))
    n = 0
    for section, about, chains in SECTIONS:
        add(new.new_markdown_cell(f"## {section}\n\n{about}"))
        for c in chains:
            n += 1
            c["n"] = n
            r = "\n\n*This chain needs R. Without R it stops and says how to install it.*" if c.get("r") else ""
            add(new.new_markdown_cell(f"### {n}. {c['job']}{r}"))
            cell = new.new_code_cell(code_of(c), metadata={"tags": ["raises-exception"]} if c.get("r") else {})
            cell.metadata["chain"] = n
            add(cell)
            add(new.new_markdown_cell(f"**How to read it:** {c['read']}", metadata={"reads": n}))
    add(new.new_markdown_cell(f"## Good to know\n\n" + "\n\n".join(f"**{a}** {b}" for a, b in NOTES)))
    return book


# Which packages did simplydata's own code call while a chain ran? Python itself reports each call (sys.monitoring),
# and the R packages are the ones named in the R code simplydata sent.
WATCH = """
import os, re, sys, types
import atexit
import simplydata
from simplydata import _r
_HOME = os.path.dirname(os.path.abspath(simplydata.__file__)) + os.sep  # not just a folder called simplydata
_CALLED = set()
_KNOWN = ("pandas", "polars", "numpy", "scipy", "statsmodels", "matplotlib", "seaborn", "narwhals")
def _package(c):
    m = getattr(c, "__module__", None)
    if not isinstance(m, str) or m == "builtins":
        s = getattr(c, "__self__", None)
        m = s.__name__ if isinstance(s, types.ModuleType) else type(s if s is not None else c).__module__
    return str(m).split(".")[0]
def _seen(code, offset, called, first):
    if not code.co_filename.startswith(_HOME): return sys.monitoring.DISABLE
    p = _package(called)
    if p in _KNOWN: _CALLED.add(p)
_r_call = _r.r_call
def _watched_r_call(code, packages=(), *a, **k):
    named = set(packages or ()) | set(re.findall(r"\\b([A-Za-z][A-Za-z0-9.]*)::", code or ""))
    _CALLED.update({"R"} | {"R " + p for p in named - {"base", "methods", "utils", "stats"}})
    return _r_call(code, packages, *a, **k)
for _m in list(sys.modules.values()):
    if getattr(_m, "__name__", "").startswith("simplydata") and getattr(_m, "r_call", None) is _r_call: _m.r_call = _watched_r_call
_mon = sys.monitoring
_mon.use_tool_id(4, "watch"); _mon.register_callback(4, _mon.events.CALL, _seen); _mon.set_events(4, _mon.events.CALL)
atexit.register(_mon.set_events, 4, 0)
"""
LOOK = """
import json as _json
print(_json.dumps(sorted(_CALLED))); _CALLED.clear()
"""
ORDER = ["pandas", "Polars", "narwhals", "NumPy", "SciPy", "statsmodels", "matplotlib", "seaborn", "R"]


def shown(used):
    """The names as people write them: Python packages, then R, then the R packages."""
    names = [NAMES.get(p, p) for p in used]
    python = [p for p in ORDER if p in names]
    return python + sorted(p[2:] + " (R package)" for p in names if p.startswith("R "))


def run():
    import nbformat
    from nbclient import NotebookClient
    book = cells()
    client = NotebookClient(book, timeout=300, kernel_name="python3", allow_errors=False)
    title = book.cells[0]

    def aside(code):
        """Run a line that is not part of the notebook (nbclient puts it in place of cell 0, so cell 0 goes back)."""
        done = client.execute_cell(nbformat.v4.new_code_cell(code), 0, store_history=False)
        book.cells[0] = title
        return done

    with client.setup_kernel(cwd=os.environ.get("CHAINING_WORK", HERE)):
        if os.environ.get("CHAINING_START"):
            aside(os.environ["CHAINING_START"])
        for i, cell in enumerate(book.cells):
            if cell.cell_type != "code": continue
            if cell.source.startswith("%pip"): continue  # for the reader: this version is on PyPI only after its release
            client.execute_cell(cell, i)
            if cell.source.startswith("import simplydata"): aside(WATCH)
            n = cell.metadata.get("chain")
            if n:
                look = aside(LOOK)
                used = shown(json.loads(look.outputs[0].text))
                cell.metadata["packages"] = used
                note = next(m for m in book.cells if m.metadata.get("reads") == n)
                note.source += "\n\n**Working underneath:** " + ", ".join(used) + "."
                print(n, used, flush=True)
    for cell in book.cells:
        if cell.cell_type == "code": cell.metadata.pop("execution", None)
    planned = cells().cells
    assert [c.cell_type for c in book.cells] == [c.cell_type for c in planned]
    assert all(c.source.startswith(p.source) for c, p in zip(book.cells, planned))
    nbformat.validate(book)
    nbformat.write(book, NOTEBOOK)


CSS = """
@page { size: A4; margin: 13mm 12mm; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #1d2430; font-size: 10.3pt; max-width: 186mm; margin: 0 auto; }
h1 { font-size: 22pt; margin: 0 0 2mm; }
h2 { font-size: 14pt; margin: 7mm 0 1.5mm; border-bottom: 2px solid #1d2430; padding-bottom: 1mm; break-after: avoid; }
.about { break-inside: avoid; color: #444; margin: 0 0 3mm; break-after: avoid; line-height: 1.4; }
.sub { color: #444; margin-bottom: 3mm; line-height: 1.45; }
.big { display: flex; gap: 4mm; margin: 4mm 0; }
.big div { flex: 1; background: #f3f5f8; border-radius: 2mm; padding: 3mm; text-align: center; font-size: 9pt; color: #444; }
.big b { display: block; font-size: 18pt; color: #0b7a5e; }
.pair { break-inside: avoid; margin: 0 0 5mm; }
.job { break-after: avoid; font-weight: 600; font-size: 11pt; margin-bottom: 1.2mm; display: flex; align-items: center; gap: 2mm; }
.n { background: #e8ebf0; border-radius: 1.5mm; padding: 0 1.8mm; font-size: 9pt; }
.ok { margin-left: auto; color: #0b7a5e; font-size: 8.5pt; font-weight: 600; white-space: nowrap; }
pre { margin: 0; padding: 2.2mm 3mm; border-radius: 2mm; font-family: Consolas, monospace; font-size: 8.4pt; line-height: 1.42; white-space: pre-wrap; overflow-wrap: anywhere; }
.sd { background: #e9f6f1; border-left: 3px solid #0b7a5e; }
.said { margin: 1.6mm 0 0; font-size: 8.3pt; color: #444; line-height: 1.4; }
.said b { color: #1d2430; } .said div { overflow-wrap: anywhere; white-space: pre-wrap; }
.res { margin: 1.6mm 0 0; font-size: 8.2pt; }
.res table { border-collapse: collapse; } .res th, .res td { border: 0; border-bottom: 1px solid #dde3e0; padding: 0.5mm 2mm; text-align: right; font-family: Consolas, monospace; }
.res th { background: #e9f6f1; } .res p { margin: 0.6mm 0; color: #777; }
.pic { text-align: center; } .pic img { width: 100%; box-sizing: border-box; border: 1px solid #e3e6ea; border-radius: 2mm; margin-top: 1.8mm; }
.two { display: grid; grid-template-columns: 1.15fr 1fr; gap: 5mm; align-items: start; } .long { break-inside: auto; } .long pre { break-inside: avoid; font-size: 8pt; line-height: 1.3; } .long .said { font-size: 7.8pt; line-height: 1.3; }
.read { margin-top: 1.6mm; font-size: 9.4pt; line-height: 1.4; } .under { font-size: 8.4pt; color: #0b7a5e; margin-top: 0.8mm; }
.note { font-size: 9pt; color: #444; background: #fff7e0; border-left: 3px solid #d9a400; padding: 2mm 3mm; margin-top: 3mm; break-inside: avoid; line-height: 1.4; }
.foot { font-size: 8pt; color: #666; margin-top: 5mm; }
"""


def rich(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)


def outputs(cell, stops):
    said, shown = "", ""
    for o in cell.outputs:
        if o.output_type == "stream": said += o.text
        elif "data" in o:
            if "image/png" in o.data: shown += f'<div class="pic"><img src="data:image/png;base64,{o.data["image/png"].strip()}"></div>'
            elif "text/html" in o.data: shown += f'<div class="res">{re.sub(r"<style.*?</style>", "", o.data["text/html"], flags=re.S)}</div>'
            else: shown += f'<div class="res"><pre>{html.escape(o.data["text/plain"])}</pre></div>'
        else: raise SystemExit(f"error output in chain {cell.metadata.chain}")
    if said:
        said = f'<div class="said"><b>simplydata {"stops and says" if stops else "says"}:</b><div>{html.escape(said.strip())}</div></div>'
    return said, shown


def page():
    import nbformat
    book = nbformat.read(NOTEBOOK, as_version=4)
    by_n = {c.metadata["chain"]: c for c in book.cells if "chain" in c.metadata}
    notes = {c.metadata["reads"]: c.source for c in book.cells if "reads" in c.metadata}
    body, n, longest, packages = "", 0, 0, []
    for section, about, chains in SECTIONS:
        body += f"<h2>{html.escape(section)}</h2><div class='about'>{rich(about)}</div>"
        for c in chains:
            n += 1
            cell, count = by_n[n], words_in(c["code"])
            longest = max(longest, count)
            packages += [p for p in cell.metadata["packages"] if p not in packages]
            read, under = notes[n].split("\n\n")
            tag = ("needs R · " if c.get("r") else "") + f"{count} words joined"
            said, shown_here = outputs(cell, c.get("stops"))
            words = f'<div class="read">{rich(read)}</div><div class="under">{rich(under)}</div>'
            under_picture = len(said) > 1500  # a long printout: the reading note goes beside it, not below
            if 'class="pic"' in shown_here and said: rest = f'<div class="two"><div>{said}{"" if under_picture else words}</div><div>{shown_here}{words if under_picture else ""}</div></div>'
            elif 'class="pic"' in shown_here: rest = f'<div class="two"><div>{words}</div><div>{shown_here}</div></div>'
            else: rest = said + shown_here + words
            body += (f'<div class="pair{" long" if count > 10 else ""}"><div class="job"><span class="n">{n}</span>{html.escape(c["job"])}<span class="ok">{tag}</span></div>'
                     f'<pre class="sd">{html.escape(c["code"].strip())}</pre>{rest}</div>')
    big = f'<div class="big"><div><b>{n}</b>chains, each one run</div><div><b>{longest}</b>words in the longest chain</div><div><b>{len([p for p in packages if p != "R"])}</b>packages working underneath{", plus R" if "R" in packages else ""}</div></div>'
    text = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{CSS}</style></head><body><h1>{TITLE}</h1>'
            f'<div class="sub">{rich(INTRO)}</div>{big}' + "".join(f'<div class="sub">{rich(t)}</div>' for t in HOW_TO_READ) + body
            + "<h2>Good to know</h2>" + "".join(f'<div class="note"><b>{html.escape(a)}</b> {rich(b)}</div>' for a, b in NOTES)
            + f'<div class="foot">{rich(FOOT)}</div></body></html>')
    open(PAGE, "w", encoding="utf-8").write(text)
    print("chains", n, "longest", longest, "packages", len(packages), packages)


if __name__ == "__main__":
    {"run": run, "page": page}[sys.argv[1]]()
