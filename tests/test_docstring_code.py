"""Every line of code in the text of every word (its docstring, printed by sdata.help() and in the manual) runs as it
stands, in the order written: a reader who types the lines one after the other gets no error.

The lines start from what the word's own help example has made before it (its practice table, a chart), as the reader
of the entry has too. A line that needs a file or a table of the reader is listed in MARKED with the reason, and a
marked line that does run is a mark to take away: nothing is left out in silence. Code inside a sentence is not run."""

import contextlib
import importlib.util
import inspect
import io
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from simplydata import learn

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("make_manual", ROOT / "docs" / "make_manual.py")
manual = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(manual)

FILE = "a file of the reader"
OWN = "a table or an array of the reader"
# columns that no practice table has, in the texts of the chart words: to correct there (the text must say "your own
# table", or use a practice table)
COLUMNS = "columns of no practice table"
# {word: {how the line starts: why it cannot run here}}
MARKED = {
    "sdata.chart": {"sdata.chart(table)": OWN, 'sdata.chart("my_file.xlsx")': FILE},
    "draw_lines": {'chart.draw_lines(x="longitude"': COLUMNS, 'chart.draw_lines(x="timepoint"': COLUMNS},
    "draw_dots": {'chart.draw_dots(x="flipper"': COLUMNS, 'chart.draw_dots(x="total_bill"': COLUMNS},
    "draw_histogram": {'chart.draw_histogram(x="flipper_length_mm"': COLUMNS},
    "draw_boxes": {'chart.draw_boxes(x="site"': COLUMNS},
    "draw_pie": {'chart.draw_pie(labels="answer"': COLUMNS, 'chart.draw_pie(labels="country"': COLUMNS},
    "draw_polar": {'chart.draw_polar(angle="wind_direction", distance="wind_speed", drawn_as="bars")':
                   "the practice table has one direction twice: one row for each angle is needed"},
    "fit_line": {'chart.draw_dots(x="total_bill"': COLUMNS},
    "draw_cubes_3d": {'chart.draw_cubes_3d(x="east", y="north", z="level"': COLUMNS},
    "draw_flow_arrows_3d": {'chart.draw_flow_arrows_3d(x="east"': COLUMNS},
    "draw_spectrum": {'chart.draw_spectrum("signal", "vibration"': "the chart holds this word already: a new chart is needed"},
    "sdata.table": {'sdata.table("': FILE, "sdata.table([{": "stands for a longer list (...)",
                    'everything = sdata.table("results.xlsx"': FILE, "everything.": FILE},
    "table.save": {'sdata.table("results.xlsx"': FILE, 'everything = sdata.table("results.xlsx"': FILE,
                   "everything.": FILE},
    "table.compare_to_truth": {'table.compare_to_truth("risk"': OWN},
    "sdata.number_list": {'sdata.number_list("': FILE},
    "nums.find_average": {"numbers.find_average(weights=[1, 2, 1])": "the numbers of the example are 5, the weights 3"},
    "sdata.number_grid": {"sdata.number_grid(table)": OWN},
    "sdata.number_block": {'sdata.number_block("': FILE, "sdata.number_block(array)": OWN, "sdata.number_block(table,": OWN,
                           "sdata.number_block(like=plate": OWN, "sdata.number_block(tensor)": OWN},
}


def _code(key):
    """The pieces of code of a word's text, in order."""
    doc = inspect.getdoc(learn._function(key)) or ""
    return [text for paragraph in manual.doc_pieces(doc) for kind, text, _ in paragraph if kind == "code"]


WITH_CODE = [k for k in learn._all_keys() if k not in learn.OPTIONS and learn._function(k) is not None and _code(k)]


@pytest.mark.parametrize("key", WITH_CODE)
def test_the_code_in_the_text_of_a_word_runs(key, tmp_path, monkeypatch):
    from simplydata._r import RMissing

    monkeypatch.chdir(tmp_path)
    lines = learn.HELP_EXAMPLES[key].splitlines()
    at = next(i for i, line in enumerate(lines) if learn._find_call(line, learn._word(key), learn._prefixes(key)))
    space = {"__name__": "__main__"}
    wrong = []
    with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter("ignore")  # chart.show() with no screen only warns
        exec("import simplydata as sdata\n" + "\n".join(lines[:at]), space)
        for source in _code(key):
            why = next((w for start, w in MARKED.get(key, {}).items() if source.startswith(start)), None)
            try:
                exec(compile(source, f"<{key}>", "exec"), space)
            except RMissing:
                raise  # needs R: conftest.py skips the test without R, and fails it where R must be there
            except Exception as stop:
                if why is None:
                    wrong.append(f"{source}\n    stops: {type(stop).__name__}: {stop}")
            else:
                if why is not None:
                    wrong.append(f"{source}\n    runs: take its mark away ({why})")
    plt.close("all")
    assert not wrong, "\n".join(wrong)


def test_each_mark_belongs_to_a_line():
    for key, starts in MARKED.items():
        for start in starts:
            assert any(source.startswith(start) for source in _code(key)), f"{key}: no line starts with {start}"


def test_the_texts_hold_many_lines_of_code():
    """The test above runs only the lines that make_manual.doc_pieces() finds."""
    assert sum(len(_code(key)) for key in WITH_CODE) > 900
