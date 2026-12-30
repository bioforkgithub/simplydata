"""The options printed beside each word in sdata.help(), the manual and the dictionary: "needed" is true, and a word
that takes values by name says so."""

import importlib.util
import inspect
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

from simplydata import learn
from simplydata._needed_options import NEEDED, ONE_OF

ROOT = Path(__file__).resolve().parents[1]
KEYS = [k for k in learn._all_keys() if learn._function(k) is not None]


def _docs(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "docs" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


finder = _docs("make_needed_options")
manual = _docs("make_manual")


@pytest.mark.parametrize("key", [k for k in KEYS if k not in learn.OPTIONS])
def test_needed_is_what_the_word_stops_without(key, tmp_path, monkeypatch):
    """Calls the word without each option (docs/make_needed_options.py)."""
    monkeypatch.chdir(tmp_path)
    try:
        found = finder.find_needed(key)
        assert (NEEDED.get(key, ()), ONE_OF.get(key, ())) == found, "Run: python docs/make_needed_options.py"
    finally:
        plt.close("all")


def test_the_list_names_only_words_and_options_there_are():
    for key, options in [*NEEDED.items(), *((key, sum(groups, ())) for key, groups in ONE_OF.items())]:
        assert set(options) <= set(inspect.signature(learn._function(key)).parameters), key


@pytest.mark.parametrize("key", ["table.check_if_all_values_in", "table.turn_into_yes_or_no",
                                 "grid.find_distance_to_nearest", "table.keep_rows_where"])
def test_one_of_several_conditions_is_enough(key, capsys):
    """is_above= was printed as "needed" where is_below= does as well, and keep_rows_where() named no condition."""
    (group,) = ONE_OF[key]
    assert {"is_above", "is_below", "is_equal_to"} <= set(group) and not set(group) & set(NEEDED.get(key, ()))
    lines = "\n".join(learn._options_text(key))
    assert re.search(rf"{group[0]}= +one of these is needed", lines) and lines.count("or this one") == len(group) - 1
    assert "one of these is needed" in manual._options_table(key)
    assert "one of these is needed: " in _docs("make_dictionary").main_options(key)


def test_a_needed_option_is_printed_as_needed(capsys):
    """compare_averages_of() stops without a column; find_average_of() then gives the average of every column."""
    for key, needed in (("table.compare_averages_of", True), ("table.find_average_of", False)):
        line = next(line for line in learn._options_text(key) if "column=" in line)
        row = next(r for r in manual._options_table(key).splitlines() if manual.code("column=") in r)
        assert ("needed" in line, "needed" in row) == (needed, needed), key


@pytest.mark.parametrize("key", KEYS)
def test_a_word_that_takes_values_by_name_never_gets_the_empty_brackets_sentence(key):
    """formula.find_value_at(x=2) was printed as "none: just write the empty brackets"."""
    takes = [p for p in inspect.signature(learn._function(key)).parameters.values()
             if p.kind is p.VAR_KEYWORD and p.name in learn._BY_ANY_NAME]
    if takes:
        shown = learn._BY_ANY_NAME[takes[0].name][1]
        assert any(shown in line for line in learn._options_text(key))
        assert manual.rich(shown) in manual._options_table(key) or shown in manual._options_table(key)
        assert "empty brackets" not in manual._options_table(key) + "".join(learn._options_text(key))
    elif "empty brackets" in manual._options_table(key):
        extra = [p.name for p in inspect.signature(learn._function(key)).parameters.values() if p.name != "self"]
        assert all(name in ("args", "extra", "conditions", "kwargs") for name in extra), (key, extra)


def test_the_words_with_a_value_for_each_letter_are_known():
    for key in ("f.find_value_at", "f.put_in"):
        assert ("letter=", "a value for each letter", "") in learn._option_rows(key)
    rows = learn._option_rows("sdata.distribution")
    assert any(name == "name=" for name, _, _ in rows) and not any(name.endswith("...") for name, _, _ in rows)


# ---------------------------------------------------------------- the one-line summaries
@pytest.mark.parametrize("key", learn._all_keys())
def test_a_summary_ends_before_the_example(key):
    """The cheat sheet printed "The top and the bottom of a fraction, as two formulas. top,."."""
    summary = learn._summary(key)
    whole = summary == "A small table to practise with."
    assert whole or not summary.endswith((",.", " with.")) and " = numbers." not in summary, summary


# ---------------------------------------------------------------- how a docstring becomes a page of the manual
def test_code_over_several_lines_stays_one_piece():
    text = ('table.add_group_column("level", from_column="marks",\n'
            '                       cut_at=[50, 70],\n'
            '                       names=["low", "middle", "high"])\nNext comes a sentence.')
    pieces = manual.doc_pieces(text)[0]
    assert [kind for kind, _, _ in pieces] == ["code", "prose"]
    assert pieces[0][1].count("\n") == 2 and pieces[0][1].endswith('"high"])')
    tex = manual._doc_text(text)
    assert tex.count(r"\codeline{") == 3 and "names=" in tex.split("Next")[0]
    assert tex.startswith(r"\codeline{") and tex.count("{") == tex.count("}")  # no space before a line without indent


@pytest.mark.parametrize("prose", ['table.keep_rows_where("a", is_above=1) and the rest go on as before.',
                                   "x = the number of hours"])
def test_a_sentence_that_starts_like_code_is_no_code(prose):
    assert manual.doc_pieces(prose) == [[("prose", prose, "")]]


def test_a_function_of_the_reader_is_code_with_its_indent():
    text = "Your own rule:\n  def spread(values):\n      return max(values) - min(values)\nThen use it."
    kinds = [(kind, words) for kind, words, _ in manual.doc_pieces(text)[0]]
    assert kinds == [("prose", "Your own rule:"),
                     ("code", "def spread(values):\n    return max(values) - min(values)"), ("prose", "Then use it.")]
    assert r"\hspace*{4ex}" in manual._doc_text(text)


def test_every_dash_of_a_run_stays_a_dash():
    assert manual.esc("Asha----") == "Asha-{}-{}-{}-"


@pytest.mark.parametrize("option, heading", [
    ("after use_survey_design()", "After "), ("with yes/no columns", "With "), ('test_method="tukey"', "With ")])
def test_the_heading_of_a_box_is_a_sentence(option, heading):
    lead, _ = manual.option_heading(option)
    assert lead.startswith(heading) and "ith with" not in lead.lower() and "With " + manual.code("after") not in lead


def test_the_note_of_a_box_is_whole_sentences():
    assert manual._as_sentences("simplydata also says how many. simplydata also says in a sentence what changed.") == (
        "simplydata also says how many. It also says in a sentence what changed.")
    assert manual._as_sentences("the sentence says how many.") == "The sentence says how many."
