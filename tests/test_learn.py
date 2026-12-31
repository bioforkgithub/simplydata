"""The learning tools: example tables, sdata.show_all_words(), sdata.help(), sdata.show_lesson() and the dictionary."""

import contextlib
import datetime
import importlib.util
import inspect
import io
import re
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import learn
from simplydata.data import EXAMPLES

ROOT = Path(__file__).resolve().parents[1]
KEYS = learn._all_keys()


def _run(code, folder, monkeypatch):
    """Run an example the way a learner would: as a script in an empty folder."""
    monkeypatch.chdir(folder)
    printed = io.StringIO()
    try:
        with warnings.catch_warnings(), contextlib.redirect_stdout(printed):
            warnings.simplefilter("ignore")  # chart.show() with no screen only warns
            exec(compile(code, "<example>", "exec"), {"__name__": "__main__"})
    finally:
        print(printed.getvalue(), end="")
        plt.close("all")
    assert "is now called" not in printed.getvalue(), "an example uses an old name"


def _saved_files(code):
    return re.findall(r'\.save\("([^"]+)"', code)


# ---------------------------------------------------------------- example tables
def _empty(table, column):
    """How many cells of a column are empty, read with simplydata words."""
    values = table.get_column(column)
    if hasattr(values, "count_empty_numbers"):
        return values.count_empty_numbers()
    return sum(v is None for v in values)


def _is_dates(table, column):
    return all(v is None or isinstance(v, (datetime.date, datetime.datetime)) for v in table.get_column(column))


@pytest.mark.parametrize("name", list(EXAMPLES))
def test_example_tables_load_with_the_columns_described(name, capsys):
    table = sdata.get_example(name)
    assert type(table).__name__ == "Table"  # a pandas DataFrame up to simplydata 0.2.x
    if name == "bcg":  # real data: the 13 BCG trials (Colditz et al. 1994)
        assert len(table) == 13
    elif name == "fjord_stations":  # the eight stations of the fjord cruise
        assert len(table) == 8
    else:
        assert len(table) >= 20
    columns = table.get_column_names()
    assert columns == list(EXAMPLES[name][1])
    empty = {c: _empty(table, c) for c in columns}
    with_empty = {c for c, n in empty.items() if n}
    if name == "shop":  # the one table made for practising empty cells and dates
        assert with_empty and _is_dates(table, "date")
    elif name == "school":  # empty sleep cells, for multiple imputation
        assert with_empty == {"sleep"}
    elif name == "river":  # missing days and a few empty level cells, for add_missing_dates and filling
        assert with_empty == {"level"} and _is_dates(table, "date") and len(table) < 2 * 731
    elif name == "admissions":  # S3b-3: dates for add_time_and_event_columns; most first_esbl cells are empty
        assert with_empty == {"first_esbl"}
        assert all(_is_dates(table, c) for c in ("admitted", "discharged", "first_esbl"))
    elif name == "course_feedback":  # S3d-1: a few answers left empty, for count_each(columns=, in_order=)
        assert with_empty == {"materials", "pace"}
    elif name == "ability_tests":  # S3c-2: made up after Holzinger & Swineford (1939); one grade is empty, as there
        assert with_empty == {"grade"} and empty["grade"] == 1
    elif name == "fjord_samples":  # tables phase: most notes are empty; sample_id is stored as a number
        assert with_empty == {"notes"} and _is_dates(table, "sampled_local")
        assert table.get_cell_at(row=6, column="sample_id") == 7
    elif name == "fjord_lab":  # messy on purpose: 2 empty rows and an empty column, IDs kept as text ("001")
        assert with_empty == set(columns) and empty["checked_by"] == len(table)
        assert table.get_column("sample_id")[:2] == ["001", "001"] and "141" in table.get_column("sample_id")
    elif name == "fjord_logger":
        assert not with_empty and _is_dates(table, "time_utc")
    else:
        assert not with_empty
    capsys.readouterr()


def test_example_without_name_lists_tables(capsys):
    assert sdata.get_example() is None
    out = capsys.readouterr().out
    for name in EXAMPLES:
        assert f'sdata.get_example("{name}")' in out


def test_example_misspelt_says_did_you_mean():
    with pytest.raises(sdata.SimplydataError, match=r'Did you mean sdata.get_example\("weather"\)'):
        sdata.get_example("wether")


def test_example_accepts_capitals_and_csv_ending():
    found, marks = sdata.get_example("Marks.csv"), sdata.get_example("marks")
    assert found.get_column_names() == marks.get_column_names() and len(found) == len(marks)
    assert found.get_column("name") == marks.get_column("name")


def test_example_files_are_inside_the_package():
    folder = ROOT / "src" / "simplydata" / "data"
    for name in EXAMPLES:
        assert (folder / f"{name}.csv").is_file()


# ---------------------------------------------------------------- the grouping
def _public_ps_functions():
    skip = {"Chart", "NumberBlock", "NumberGrid", "Numbers", "SimplydataError", "System", "Table", "__version__"}
    return [n for n in sdata.__all__ if n not in skip]


def test_every_chart_word_is_in_a_group():
    aliases = {a for names in learn._aliases().values() for a in names}
    missing = [w for w in sdata.Chart._word_names() if w not in KEYS and w not in aliases]
    assert not missing, f"Add these words to a group in learn.GROUPS: {missing}"


def test_every_table_word_is_in_a_group():
    aliases = {a for key, names in learn._aliases().items() if key.startswith("table.") for a in names}
    missing = [w for w in sdata.Table._word_names() if f"table.{w}" not in KEYS and w not in aliases]
    assert not missing, f"Add these table words to a group in learn.GROUPS: {missing}"


def test_every_numbers_word_is_in_a_group():
    missing = [w for w in sdata.Numbers._word_names() if f"nums.{w}" not in KEYS]
    assert not missing, f"Add these number words to a group in learn.GROUPS: {missing}"


def test_every_grid_word_is_in_a_group():
    """Grid words that numbers also have (add, average, undo ...) are explained once, as nums words."""
    missing = [w for w in sdata.NumberGrid._word_names() if f"grid.{w}" not in KEYS and f"nums.{w}" not in KEYS]
    assert not missing, f"Add these grid words to a group in learn.GROUPS: {missing}"


def test_every_distribution_word_is_in_a_group():
    from simplydata.distributions import Distribution

    missing = [w for w in Distribution._word_names() if f"dist.{w}" not in KEYS]
    assert not missing, f"Add these distribution words to a group in learn.GROUPS: {missing}"


def test_every_ps_function_is_in_a_group():
    missing = [n for n in _public_ps_functions() if f"sdata.{n}" not in KEYS]
    assert not missing, f"Add these to a group in learn.GROUPS: {missing}"


def test_groups_have_no_unknown_or_repeated_words():
    assert len(KEYS) == len(set(KEYS))
    for key in KEYS:
        if key in learn.OPTIONS:
            for word in learn.OPTIONS[key]["words"]:
                params = inspect.signature(getattr(sdata.Chart, word)).parameters
                assert key[:-1] in params, f"{word} has no option {key}"
        else:
            assert callable(learn._function(key)), key


def test_every_word_has_a_summary_example_and_help_example():
    for key in KEYS:
        assert learn._summary(key), key
        assert learn._short_example(key), key
        assert key in learn.HELP_EXAMPLES, f"Add a help example for {key}"
    assert set(learn.HELP_EXAMPLES) <= set(KEYS)


def test_aliases_are_found():
    aliases = learn._aliases()
    assert "use_color" in aliases["use_colour"]
    assert "put_legend_on_top" in aliases["put_legend_at_top"]
    assert "put_legend_at_right" in aliases["put_legend_on_right"]
    assert "bars" not in aliases and "draw_bars" not in aliases  # old names are not other spellings


# ---------------------------------------------------------------- sdata.show_all_words()
def test_words_prints_every_word_in_its_group(capsys):
    sdata.show_all_words()
    out = capsys.readouterr().out
    for group, keys in learn.GROUPS:
        assert group in out
        for key in keys:
            assert f"  {learn._display(key)} " in out
    assert 'chart.draw_bars(x="subject", y="marks", colour="class")' in out
    assert 'table.keep_rows_where("marks", is_above=50)' in out
    assert "(also: use_color)" in out


# ---------------------------------------------------------------- sdata.help()
@pytest.mark.parametrize("key", KEYS)
def test_help_for_every_word(key, capsys):
    sdata.help(key)
    out = capsys.readouterr().out
    assert learn._call_form(key) in out
    assert "Example you can run:" in out
    assert learn.HELP_EXAMPLES[key].splitlines()[-1] in out


@pytest.mark.parametrize("typed", ["draw_bars", "chart.draw_bars", "draw_bars()", ".draw_bars()", "sdata.draw_bars"])
def test_help_understands_ways_of_writing_a_word(typed, capsys):
    sdata.help(typed)
    assert capsys.readouterr().out.startswith("chart.draw_bars()")


@pytest.mark.parametrize("typed", ["bars", "bars()", "chart.bars", "sdata.bars"])
def test_help_for_an_old_way_of_writing_a_word_points_to_the_new_one(typed, capsys):
    sdata.help(typed)
    out = capsys.readouterr().out
    assert out.startswith('"chart.bars" is now called "chart.draw_bars"') and "\nchart.draw_bars()\n" in out


@pytest.mark.parametrize("typed, expected", [
    ("chart", "sdata.chart()"), ("draw_all_pairs", "sdata.draw_all_pairs()"), ("show=", "show="), ("error", "error="),
    ("use_color", "chart.use_colour()"), ("put_legend_on_top", "chart.put_legend_at_top()"),
])
def test_help_finds_ps_words_options_and_spellings(typed, expected, capsys):
    sdata.help(typed)
    assert capsys.readouterr().out.startswith(expected)


def test_help_accepts_the_step_itself(capsys):
    sdata.help(sdata.Chart.draw_histogram)
    assert capsys.readouterr().out.startswith("chart.draw_histogram()")
    sdata.help(sdata.Table.keep_rows_where)
    assert capsys.readouterr().out.startswith("table.keep_rows_where()")
    sdata.help(sdata.Table.save)
    out = capsys.readouterr().out
    assert out.startswith("table.save()") and "chart.save()" not in out


@pytest.mark.parametrize("typed", ["keep_rows_where", "table.keep_rows_where", "keep_rows_where()",
                                   "table.keep_rows_where()"])
def test_help_finds_table_words(typed, capsys):
    sdata.help(typed)
    assert capsys.readouterr().out.startswith("table.keep_rows_where()")


def test_help_for_a_word_on_charts_and_tables_explains_both(capsys):
    sdata.help("save")
    out = capsys.readouterr().out
    assert out.startswith("chart.save()") and "\ntable.save()\n" in out
    assert 'sdata.help("table.save")' in out
    sdata.help("table.save")
    out = capsys.readouterr().out
    assert out.startswith("table.save()") and "chart.save()" not in out
    sdata.help("chart.save")
    out = capsys.readouterr().out
    assert out.startswith("chart.save()") and "table.save()" not in out


@pytest.mark.parametrize("typed, expected", [
    ("nums.find_average", "numbers.find_average()"), ("numbers.find_average", "numbers.find_average()"),
    ("grid.get_row", "grid.get_row()"),
    ("swap_rows_and_columns", "table.swap_rows_and_columns()"), ("grid.swap_rows_and_columns", "grid.swap_rows_and_columns()"), ("number_list", "sdata.number_list()"),
])
def test_help_finds_number_words(typed, expected, capsys):
    sdata.help(typed)
    assert capsys.readouterr().out.startswith(expected)


def test_help_table_word_options_hide_internal_details(capsys):
    sdata.help("keep_rows_where")
    out = capsys.readouterr().out
    assert re.search("  is_above= +one of these is needed", out) and "not given" not in out and "extra" not in out


def test_help_unknown_word_says_did_you_mean(capsys):
    sdata.help("histogarm")
    out = capsys.readouterr().out
    assert 'no word called "histogarm"' in out
    assert 'sdata.help("draw_histogram")' in out


def test_help_without_word_explains_help(capsys):
    sdata.help()
    out = capsys.readouterr().out
    assert 'sdata.help("draw_bars")' in out and "sdata.show_all_words()" in out and "sdata.show_lesson()" in out


def test_help_shows_options_with_defaults(capsys):
    sdata.help("draw_bars")
    out = capsys.readouterr().out
    assert re.search(r'show=\s+normally "average"', out)
    assert "sideways=" in out


@pytest.mark.parametrize("key", list(learn.HELP_EXAMPLES))
def test_every_help_example_runs(key, tmp_path, monkeypatch, capsys):
    code = learn.HELP_EXAMPLES[key]
    _run(code, tmp_path, monkeypatch)
    for name in _saved_files(code):
        assert (tmp_path / name).stat().st_size > 0, name


# ---------------------------------------------------------------- docstring examples
def _doc_example_code(key):
    """The word's own short example (from its docstring, as sdata.show_all_words() and the dictionary show
    it), after the lines of its help example that come before it: the example table and, for
    steps such as fit_line, the chart step they go on."""
    word = learn._word(key)
    lines = learn.HELP_EXAMPLES[key].splitlines()
    if key in learn.OPTIONS:
        at = next(i for i, line in enumerate(lines) if key in line)
    else:
        at = next(i for i, line in enumerate(lines) if learn._find_call(line, word, learn._prefixes(key)))
    return "\n".join(lines[:at] + [f"_result = {learn._short_example(key)}"])


@pytest.mark.parametrize("key", [k for k in KEYS if k not in learn.OPTIONS])
def test_every_word_has_an_example_in_its_docstring(key):
    doc = inspect.getdoc(learn._function(key))
    assert learn._find_call(doc, learn._word(key), learn._prefixes(key)), f"Add an example to {key}'s docstring"


@pytest.mark.parametrize("key", KEYS)
def test_docstring_table_is_the_help_example_table(key):
    """A docstring that names its table, (with sdata.get_example("weather")), must match sdata.help's example."""
    if key in learn.OPTIONS:
        return
    named = learn._TABLE.search(inspect.getdoc(learn._function(key)) or "")
    if named:
        help_table = learn._TABLE.search(learn.HELP_EXAMPLES[key])
        assert help_table and help_table.group(1) == named.group(1), key


def test_the_docstring_table_pattern_still_finds_tables():
    """The test above checks only the docstrings the pattern finds: after sdata.example became sdata.get_example the
    pattern found none, and the test checked nothing. Many docstrings name their table, so it must find many."""
    named = [k for k in KEYS if k not in learn.OPTIONS
             and learn._TABLE.search(inspect.getdoc(learn._function(k)) or "")]
    assert len(named) > 100, len(named)


@pytest.mark.parametrize("key", KEYS)
def test_every_docstring_example_runs_and_draws(key, tmp_path, monkeypatch, capsys):
    code = _doc_example_code(key)
    monkeypatch.chdir(tmp_path)
    space = {"__name__": "__main__"}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # chart.show() with no screen only warns
        exec(compile(code, f"<{key} example>", "exec"), space)
        result = space["_result"]
        target = result if hasattr(result, "save") else space.get("chart", space.get("charts", space.get("page")))
        if target is not None:
            saved = _saved_files(learn.HELP_EXAMPLES[key])
            if any(getattr(target, f"_is_simplydata_{kind}", False) for kind in ("table", "numbers", "grid", "block")):
                ending = ".csv"  # a table, numbers or a grid saves as a table file
            else:
                ending = Path(saved[-1]).suffix if saved else ".png"
            target.save(f"doc_example{ending}")
            assert (tmp_path / f"doc_example{ending}").stat().st_size > 0
    plt.close("all")


# ---------------------------------------------------------------- sdata.show_lesson()
LESSON_NUMBERS = range(1, len(learn.LESSONS) + 1)


def test_the_lesson_count(capsys):
    assert len(learn.LESSONS) == 38
    sdata.show_lesson()
    out = capsys.readouterr().out
    assert "38 lessons" in out
    for i in LESSON_NUMBERS:
        assert f"sdata.show_lesson({i})" in out


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_lesson_prints_all_its_parts(number, capsys):
    sdata.show_lesson(number)
    out = capsys.readouterr().out
    les = learn.LESSONS[number - 1]
    assert les["title"] in out
    for heading in ("In this lesson you will learn", "What each line does", "Try it yourself"):
        assert heading in out
    for _, steps in les["parts"]:
        for code, _ in steps:
            assert f"    {code}" in out


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_every_lesson_example_runs(number, tmp_path, monkeypatch, capsys):
    for code in learn.lesson_code(number):
        _run(code, tmp_path, monkeypatch)
        for name in _saved_files(code):
            assert (tmp_path / name).stat().st_size > 0, name


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_lesson_words_are_real_words(number):
    for word in learn.LESSONS[number - 1]["words"]:
        assert learn._lookup(word) is not None, word


def test_every_group_comes_up_in_a_lesson():
    """The lessons do not need to show every word, but each group must come up."""
    taught = {learn._lookup(w) for les in learn.LESSONS for w in les["words"]}
    for group, keys in learn.GROUPS:
        assert taught & set(keys), f"No lesson teaches anything from {group}"


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_lessons_use_tables_and_charts(number):
    """Every lesson works with separate objects: sdata.table, sdata.chart or table.start_chart()."""
    code = "\n".join(learn.lesson_code(number))
    assert any(way in code for way in ("sdata.table(", "sdata.chart(", ".start_chart()")), number
    for gone in ("sdata.start", "story"):
        assert gone not in code, f"lesson {number} uses {gone}"


@pytest.mark.parametrize("bad", [0, 39, "1", 1.0, True])
def test_wrong_lesson_number_is_explained(bad):
    with pytest.raises(sdata.SimplydataError, match="lessons 1 to 38"):
        sdata.show_lesson(bad)


# ---------------------------------------------------------------- every word at a glance
def _glance_text() -> str:
    """The first pages of the dictionary .tex (every word at a glance; this was the cheat sheet)."""
    written = DICTIONARY.read_text(encoding="utf-8")
    start, end = written.index(r"\label{glance}"), written.index(r"\end{glancetable}")
    return written[start:end]


def test_dictionary_front_pages_list_every_word_in_order():
    """The words at a glance are the words of sdata.show_all_words(), group by group, in its order."""
    glance = _glance_text()
    groups = re.findall(r"\\glancegroup\{([^}]*)\}", glance)
    assert groups == [_tex_plain(group) for group, _ in learn.GROUPS]
    shown = re.findall(r"\\glanceword\{\\hyperref\[[^]]*\]\{\\code\{([^}]*)\}", _tex_plain(glance))
    assert shown == [learn._display(k) for _, keys in learn.GROUPS for k in keys]


# ---------------------------------------------------------------- solutions and the manual
SOLUTIONS = [(n, t) for n in LESSON_NUMBERS for t in range(1, len(learn.LESSONS[n - 1]["task"]) + 1)]


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_every_task_has_a_worked_solution(number):
    les = learn.LESSONS[number - 1]
    solutions = learn.lesson_solutions(number)
    assert len(solutions) == len(les["task"]), f"lesson {number}: one solution for each task"
    for source, explain in solutions:
        assert source.startswith("import simplydata as sdata\n"), "a solution runs on its own"
        assert explain.strip() and "\n" not in explain


@pytest.mark.parametrize("number, task", SOLUTIONS)
def test_every_solution_runs(number, task, tmp_path, monkeypatch, capsys):
    source, _ = learn.lesson_solutions(number)[task - 1]
    _run(source, tmp_path, monkeypatch)
    for name in _saved_files(source):
        assert (tmp_path / name).stat().st_size > 0, name


def test_lesson_shows_solutions_only_when_asked(capsys):
    sdata.show_lesson(3)
    out = capsys.readouterr().out
    assert "Solutions" not in out and "sdata.show_lesson(3, solutions=True)" in out
    sdata.show_lesson(3, solutions=True)
    out = capsys.readouterr().out
    assert "\nSolutions\n" in out
    for source, _ in learn.lesson_solutions(3):
        for line in source.splitlines():
            assert f"        {line}" in out


def _make_manual():
    spec = importlib.util.spec_from_file_location("make_manual", ROOT / "docs" / "make_manual.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_manual_is_up_to_date():
    """The manual's LaTeX is made from the code; it must match what the code makes now."""
    written = (ROOT / "docs" / "manual" / "simplydata_manual.tex").read_text(encoding="utf-8")
    assert written == _make_manual().make(), "Run: python docs/make_manual.py"


def test_manual_has_every_figure_and_word():
    manual = _make_manual()
    tex = (ROOT / "docs" / "manual" / "simplydata_manual.tex").read_text(encoding="utf-8")
    for figure in re.findall(r"\\includegraphics\[[^\]]*\]\{([^}]+)\}", tex):
        assert (ROOT / "docs" / "manual" / figure).is_file(), f"{figure} is missing: run python docs/make_manual.py"
    entries = set(re.findall(r"^\\wordentry\{.*\}\{(word:[^}]+)\}$", tex, flags=re.M))
    assert entries == {manual.label(key) for key in KEYS}, "every word has one dictionary entry"
    for number in LESSON_NUMBERS:
        assert re.search(rf"^\\unsection\{{Lesson {number}: .*\}}\{{solutions:{number}\}}$", tex, flags=re.M), number


def _calls_in(latex):
    """(code, word, options) for each call written by hand in \\code{...}."""
    for code in re.findall(r"\\code\{((?:[^{}]|\{[^{}]*\})*)\}", latex):
        code = code.replace("\\_", "_").replace("\\%", "%")
        bare = re.sub(r'"[^"]*"', '""', code)  # formulas inside quotes are not calls
        for m in re.finditer(r"\b([a-z_]\w*)\(", bare):
            depth, i = 1, m.end()
            while i < len(bare) and depth:
                depth += {"(": 1, ")": -1}.get(bare[i], 0)
                i += 1
            args = bare[m.end():i - 1]
            while True:  # only the options of this call, not of calls inside it
                shorter = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", args)
                if shorter == args:
                    break
                args = shorter
            yield code, m.group(1), re.findall(r"\b(\w+)\s*=", args)


def test_hand_written_manual_text_uses_current_words_and_options():
    """The ideas chapters and the introduction are typed by hand: their words and options must
    be today's names (an old word or option name stops with the new name, and the manual teaches the new one)."""
    texts = [(ROOT / "docs" / "manual" / "ideas.tex").read_text(encoding="utf-8"),
             _make_manual().GETTING_STARTED]
    keys = learn._all_keys()
    checked = 0
    for text in texts:
        for code, word, options in _calls_in(text):
            found = [k for k in keys if learn._word(k) == word]
            assert found, f"{word}() in \\code{{{code}}} is not a simplydata word"
            names = set()
            for key in found:
                names |= set(inspect.signature(learn._function(key)).parameters)
            unknown = [o for o in options if o not in names]
            assert not unknown, f"\\code{{{code}}}: {word}() has no option {unknown}"
            checked += 1
    assert checked > 20


def test_lesson_count_is_not_typed_by_hand():
    tex = (ROOT / "docs" / "manual" / "simplydata_manual.tex").read_text(encoding="utf-8")
    words = _make_manual().in_words(len(learn.LESSONS))
    assert f"{words.capitalize()} short lessons" in tex
    assert f"There are {words} short lessons" in (ROOT / "README.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the dictionary
DICTIONARY =ROOT / "docs" / "manual" / "simplydataDictionary.tex"


def _tex_plain(text: str) -> str:
    """LaTeX as plain text for the checks: no \\allowbreak{} and no escaped underscores."""
    return text.replace(r"\allowbreak{}", "").replace(r"\_", "_").replace(r"\&", "&")


def _make_dictionary():
    spec = importlib.util.spec_from_file_location("make_dictionary", ROOT / "docs" / "make_dictionary.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_dictionary_is_up_to_date():
    """The dictionary's LaTeX is made from the code (with the manual's page numbers written in it)."""
    dictionary = _make_dictionary()
    written = DICTIONARY.read_text(encoding="utf-8")
    pages = dictionary.pages_in(written)
    assert written == dictionary.make(pages, dictionary.fingerprint_in(written)), \
        "Run: python docs/make_manual.py --no-run"
    assert (ROOT / "docs" / "manual" / "simplydataDictionary.pdf").is_file()


# ---------------------------------------------------------------- the cheat sheet (learning cards)
CHEAT_SHEET = ROOT / "docs" / "simplydata_cheat_sheet.tex"


def _make_cheat_sheet():
    spec = importlib.util.spec_from_file_location("make_cheat_sheet", ROOT / "docs" / "make_cheat_sheet.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_cheat_sheet_is_up_to_date():
    """The cheat sheet's LaTeX is made from the code, and its PDF is there."""
    assert CHEAT_SHEET.read_text(encoding="utf-8") == _make_cheat_sheet().make(),         "Run: python docs/make_cheat_sheet.py (or the rebuild-docs workflow)"
    assert CHEAT_SHEET.with_suffix(".pdf").is_file()


def test_every_word_is_on_the_cheat_sheet():
    """Every current word has a row on its group's card, whose command (the example) names the word."""
    written = _tex_plain(CHEAT_SHEET.read_text(encoding="utf-8"))
    cards = written.split(r"\card{")[1:]
    assert len(cards) == len(learn.GROUPS), "One card for each group of words"
    missing = []
    for (group, keys), card in zip(learn.GROUPS, cards):
        commands = [line.split("}{")[0] for line in card.splitlines() if line.startswith(r"\cmd{")]
        for key in keys:
            word = key if key.endswith("=") else learn._word(key)
            if not any(word in command for command in commands):
                missing.append(f"{group}: {key}")
    assert not missing, "Not on the cheat sheet: " + ", ".join(missing)


def test_dictionary_pages_come_from_this_manual():
    """The page numbers were read from the manual as it is now, so they match its pages."""
    dictionary = _make_dictionary()
    written = DICTIONARY.read_text(encoding="utf-8")
    assert dictionary.fingerprint_in(written) == dictionary.manual_fingerprint(), \
        "The manual changed: run python docs/make_manual.py --no-run to rebuild both"


def test_dictionary_has_every_word_with_a_page():
    dictionary, manual = _make_dictionary(), _make_manual()
    written = DICTIONARY.read_text(encoding="utf-8")
    pages = dictionary.pages_in(written)
    heads = set(re.findall(r"^\\headword\{.*\}\{(dict:[^}]+)\}$", written, flags=re.M))
    for key in KEYS:
        assert dictionary.dict_label(dictionary.headword(key)) in heads, f"{key} has no entry"
        page, anchor = pages.get(manual.label(key), ("", ""))
        assert page.isdigit() and anchor, f"{key} has no manual page"
    for number in LESSON_NUMBERS:
        assert pages[f"lesson:{number}"][0].isdigit(), f"lesson {number} has no page"
    # each part of an entry ends with its manual page
    entries = re.split(r"^\\headword", written, flags=re.M)[1:]
    assert len(entries) == len(dictionary.entries())
    for entry in entries:
        assert entry.count(r"\sense{") == entry.count(r"\where{Manual \manualpage{word:")
    lesson = next(n for n in LESSON_NUMBERS if "table.keep_rows_where" in learn.LESSONS[n - 1]["words"])
    assert re.search(r"\\where\{Manual \\manualpage\{word:table\.keep-rows-where\}\{\d+\}\{[^}]+\}; "
                     rf"lesson {lesson} ", written)


def test_dictionary_lists_every_other_name_and_old_name():
    from simplydata._other_names import NUMBER_SPACES, OTHER_NAMES

    dictionary = _make_dictionary()
    written = DICTIONARY.read_text(encoding="utf-8")
    listed = {re.sub(r"\\(.)", r"\1", name) for name in re.findall(r"^\\othername\{(.*?)\}\{", written, flags=re.M)}
    for kind, names in OTHER_NAMES.items():
        # as the dictionary shows each namespace: list.contains, np.ma.compressed, rolling.mean, Matrix.rref
        prefix = {"numbers": "nums", "text": "str", "dates": "dt", "groups": "groupby", "lists": "list",
                  **NUMBER_SPACES, **dictionary.SHOWN_WITH_SPACE}.get(kind, kind)
        # a name that is also a simplydata word is written with its object in front (make_dictionary.other_names:
        # numbers.find_variance, since distribution.find_variance is a word)
        written_as = dictionary.WRITTEN.get(kind, prefix)
        for name in names:
            assert name in listed or f"{prefix}.{name}" in listed or f"{written_as}.{name}" in listed, name
    for old, _, _ in dictionary.old_names():
        assert old in listed, old
    for old in ("fit_straight_line", "all_points", "band=", "big_data="):
        assert old in listed, old


def test_the_dictionary_says_it_when_a_name_has_no_word():
    """MarkovRegression, NominalGEE and 600 more were listed as if a simplydata word did their job."""
    dictionary = _make_dictionary()
    without, names = dictionary.names_without_word(), dictionary.other_names()
    for name in ("MarkovRegression", "NominalGEE", "kriging", "read_pickle", "delete_iceberg", "np.logical_xor"):
        assert name in without, name
    for name in ("groupby", "iloc", "hist", "chisq.test", "rank", "to_pandas", "heatmap", "pie", "density"):
        assert name in names and name not in without, name
    part = dictionary._others_part(dictionary.pages_in(DICTIONARY.read_text(encoding="utf-8")))
    for line in part.split(r"\section*{Old names}")[0].splitlines():
        shown = re.match(r"\\othername\{(.*?)\}\{", line)
        if shown and shown.group(1).replace("\\_", "_") in without:
            assert "no simplydata word" in line, line
    front = dictionary.make(dictionary.pages_in(DICTIONARY.read_text(encoding="utf-8")), "0")
    counts = re.search(r"(\d+) names from other tools:\n(\d+) lead to a word, (\d+) have none", front).groups()
    assert list(map(int, counts)) == [len(names), len(names) - len(without), len(without)]


def test_the_dictionary_keeps_the_options_a_translation_needs():
    """rank was printed as add_rank_column() alone, which counts from the other end."""
    dictionary = _make_dictionary()
    lines = {m.group(1): line for line in dictionary._others_part(dictionary.pages_in(DICTIONARY.read_text(encoding="utf-8"))).splitlines()
             if (m := re.match(r"\\othername\{(.*?)\}\{", line))}
    assert "biggest\\_first=False" in lines["rank"].replace(r"\allowbreak{}", "")
    assert "sideways=True" in lines["barh"].replace(r"\allowbreak{}", "")
    assert "numbers.count" not in lines["rng.shuffle"].split("how")[0]


def test_an_r_name_is_filed_under_its_own_first_letter():
    dictionary = _make_dictionary()
    for name, letter in (("chisq.test", "C"), ("wilcox.test", "W"), ("epi.2by2", "E"), ("all.equal", "A"),
                         ("np.mean", "M"), ("str.replace", "R"), ("np.strings.add", "A")):
        assert dictionary._letter(name) == letter, name


def _examples_without_a_star():
    dictionary = _make_dictionary()
    return [key for key in learn._all_keys() if key not in learn.OPTIONS and not dictionary.needs_lines_before(key)]


@pytest.mark.parametrize("key", _examples_without_a_star())
def test_a_dictionary_example_without_a_star_runs_with_what_the_first_pages_give(key, tmp_path, monkeypatch):
    """The book said that every example runs as written; about 25 used a table or a grid it never made."""
    lines = ["import simplydata as sdata", *_make_dictionary().given_lines(key), learn._short_example(key)]
    _run("\n".join(lines), tmp_path, monkeypatch)


@pytest.mark.parametrize("text, expected", [
    ("50 % & $5 #1 {a} ~ ^ \\ _", r"50 \% \& \$5 \#1 \{a\} \textasciitilde{} \textasciicircum{} \textbackslash{} \_"),
    ("20 °C, R²", r"20 \textdegree{}C, R\textsuperscript{2}"),
    # a dash in the text prints as a dash: "Chapters 1–5" once came out as "Chapters 1--5" in the statistics book
    ("Chapters 1–5 — done -- a--b", r"Chapters 1\textendash{}5 \textemdash{} done -{}- a-{}-b"),
])
def test_manual_escapes_latex_special_characters(text, expected):
    assert _make_manual().esc(text) == expected


def test_readme_example_runs(tmp_path, monkeypatch):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    code = text.split("```python", 1)[1].split("```", 1)[0]
    assert 'sdata.get_example("marks")' in code and ".start_chart()" in code
    _run(code, tmp_path, monkeypatch)


# ---------------------------------------------------------------- old names
OLD_WORDS = {  # old name -> what sdata.help shows instead
    "fit_straight_line": "table.fit_line()",
    "show_first": "table.show_first_rows()",
    "remove_empty_rows": "table.remove_rows_with_empty_cells_in()",
    "count_empty": "table.count_empty_cells_in()",
    "fill_empty": "table.fill_empty_cells_in()",
    "done": "table.as_pandas()",
    "all_points": "chart.draw_all_dots()",
    "colour_bar_label": "chart.label_colour_bar()",
    "one_per": "chart.draw_one_chart_for_each_group_in()",
}


@pytest.mark.parametrize("old, new", list(OLD_WORDS.items()))
def test_help_for_an_old_name_points_to_the_new_one(old, new, capsys):
    sdata.help(old)
    out = capsys.readouterr().out
    where = new.split(".")[0]
    assert out.startswith(f'"{where}.{old}" is now called "{where}.{_new_word(new)}"')
    assert f"\n{new}\n" in out  # and the help of the new word follows
    assert "The old word names stopped working in version 0.3.0: write the new word." in out
    assert "still work" not in out  # an old word name never runs


def _new_word(call):
    return call.split(".", 1)[1][:-2]


@pytest.mark.parametrize("old, new, where", [
    ("band=", "with_confidence_band=", "chart.fit_line()"),
    ("above=", "is_above=", "table.keep_rows_where()"), ("for_each=", "for_each_group_in=", "table.find_average_of()"), ("big_data", "fast=", "sdata.chart()"),
    ("drawn_as", None, None),
])
def test_help_for_an_old_option_points_to_the_new_one(old, new, where, capsys):
    sdata.help(old)
    out = capsys.readouterr().out
    if new is None:  # a new option name is not a word of its own
        assert "no word called" in out
    else:
        option = old if old.endswith("=") else f"{old}="
        line = next(x for x in out.splitlines() if x.startswith(f'"{option}" is now called "{new}" in '))
        assert where in line or line.endswith(" more.")  # an old option of many words lists the first few
        assert "The old option names stopped working in version 0.4.0: write the new option." in out
        assert "still work" not in out  # an old option name never runs


def test_old_names_are_not_listed(capsys):
    sdata.show_all_words()
    out = capsys.readouterr().out
    for old in OLD_WORDS:
        assert f"  {old} " not in out and f".{old}(" not in out
    for keys in [k for _, keys in learn.GROUPS for k in keys]:
        assert learn._word(keys) not in OLD_WORDS
    glance = _tex_plain(_glance_text())
    for old in ("all_points", "colour_bar_label", "remove_empty_rows", "big_data", "one_per(", "x_from",
                ".done()", "show_first(", "band="):
        assert not re.search(r"(?<![a-z_])" + re.escape(old), glance), old
    lessons = "\n".join(code + explain for les in learn.LESSONS for _, steps in les["parts"]
                        for code, explain in steps)
    for old in ("all_points", "colour_bar_label", "remove_empty_rows", "big_data", "one_per(", "x_from",
                ".done()", "show_first(", "band=", 'error="sd"', 'chart="'):
        assert not re.search(r"(?<![a-z_])" + re.escape(old), lessons), old


def test_new_numbers_words_are_exported():
    assert isinstance(sdata.number_list([1, 2]), sdata.Numbers)
    assert isinstance(sdata.number_grid([[1, 2], [3, 4]]), sdata.NumberGrid)
    assert isinstance(sdata.make_random_numbers(how_many=3, with_seed=1), sdata.Numbers)
    assert callable(sdata.show_all_words) and callable(sdata.table)  # functions, not the subpackages
    for name in ("number_list", "number_grid", "make_random_numbers", "Numbers", "NumberGrid"):
        assert name in sdata.__all__


# ---------------------------------------------------------------- the lessons say what the data say
def _lesson(title):
    return next(lesson for lesson in learn.LESSONS if lesson["title"].startswith(title))


def _printed_by_lesson(code, folder, monkeypatch, capsys):
    capsys.readouterr()
    _run(code, folder, monkeypatch)
    return " ".join(capsys.readouterr().out.split())


def _example(lesson, start):
    """(intro, program, comments) of the example whose intro or comments hold a sentence."""
    for intro, steps in lesson["parts"]:
        comments = " ".join(comment for _, comment in steps)
        if start in intro + " " + comments:
            return intro, "\n".join(code for code, _ in steps), comments
    raise AssertionError(f"no example says {start!r}")


def test_the_note_on_the_forest_chart_names_the_country_that_loses_the_most():
    code = _lesson("Hard tricks")["solutions"][1][0]
    named = re.search(r'write_note\("(\w+) loses the most"', code)[1]
    growth = sdata.table(sdata.get_example("growth")).as_pandas().sort_values("year").groupby("country")["forest"]
    assert named == (growth.first() - growth.last()).idxmax()


def test_the_drop_of_station_b_is_a_step_and_the_lesson_says_so():
    river = sdata.table(sdata.get_example("river")).as_pandas()
    river = river[river["station"] == "Station B"].assign(date=lambda d: pd.to_datetime(d["date"]))
    before, after = river[river["date"] < "2025-03-15"], river[river["date"] >= "2025-05-01"]
    assert before["nitrate"].mean() - after["nitrate"].mean() > 1.4, "one big step"
    for part in (before, after):  # and no fall before or after it
        year = (part["date"] - part["date"].min()).dt.days / 365.25
        assert year.corr(part["nitrate"]) > 0
    _, _, comments = _example(_lesson(learn.TIME_SERIES_LESSON), "0.927")
    assert "fell in one step in spring 2025" in comments and "Always draw a series" in comments
    assert "drops suddenly in spring 2025" in _example(_lesson(learn.TIME_SERIES_LESSON), "The smoothed nitrate")[2]


@pytest.mark.parametrize("title, which, said, printed", [
    ("Tables: summaries", 2, "r = -0.02 (95 % CI -0.49 to 0.45, p = 0.93)", "r = -0.02 (Pearson, 18 rows)"),
    ("Statistical tests", 1, "Sunnyvale is 6.88 degrees warmer than Rainbridge", "the average of Rainbridge is 6.88 lower"),
    ("Statistical tests", 1, "15.9 warmer than Frostby", "Frostby vs Sunnyvale: the average of Frostby is 15.9 lower"),
    ("Statistical tests", 1, "Rainbridge is 9.06 warmer than Frostby", "the average of Frostby is 9.06 lower"),
    ("Statistical tests", 1, "Holm-adjusted p < 0.0001 for each pair", "Holm-adjusted p < 0.0001"),
    ("A whole analysis", 0, "chi-square = 20.7, p < 0.0001", "chi-square = 20.7"),
    ("Working with a model", 0, "Harvey-Collier test, p = 0.007", "(p = 0.007)"),
])
def test_lesson_answers_give_the_numbers_that_are_printed(title, which, said, printed, tmp_path, monkeypatch, capsys):
    code, explain = _lesson(title)["solutions"][which]
    assert said in explain
    assert printed in _printed_by_lesson(code, tmp_path, monkeypatch, capsys)


def test_a_large_p_value_is_not_read_as_a_good_fit(tmp_path, monkeypatch, capsys):
    _, code, comments = _example(_lesson("Statistical tests"), "as a survey said?")
    assert "close enough" not in comments and "the data cannot tell it from 60 %" in comments
    assert "115 of 180 is 63.9 %" in comments and round(100 * 115 / 180, 1) == 63.9
    assert "about 29 of 100 studies" in comments
    assert "about 29 of 100 studies" in _printed_by_lesson(code, tmp_path, monkeypatch, capsys)


def test_the_whole_analysis_asks_the_question_it_answers():
    intro, code, _ = _example(_lesson("A whole analysis"), "with one question")
    assert "do the marks differ between the classes?" in intro and "study longer" not in intro
    assert 'compare_averages_of("marks", for_each_group_in="class")' in code


def test_the_lesson_on_empty_cells_says_which_table_has_none():
    intro, code, _ = _example(_lesson("Tables: clean the data"), "Real data often has empty cells")
    assert "The marks table has none" in intro and 'get_example("marks")' in code
    assert not sdata.table(sdata.get_example("marks")).as_pandas().isna().any().any()
    assert sdata.table(sdata.get_example("shop")).as_pandas().isna().any().any(), "so 'the practice tables' was false"


def test_words_named_in_an_answer_are_the_words_of_its_program():
    code, explain = _lesson("Fitting curves")["solutions"][2]
    assert "sdata.find_where_biggest(" in code and explain.startswith("find_where_biggest gives 25")


def test_a_line_through_three_dots_per_child_is_called_a_picture():
    """The marks table has 54 rows of 18 children: a line through them is no test on 54 children."""
    marks = sdata.table(sdata.get_example("marks")).as_pandas()
    assert (len(marks), marks["name"].nunique()) == (54, 18)
    assert "The 54 dots come from 18 children" in _example(_lesson("Statistics: averages"), "Add the best straight")[2]
    assert "Each child has three dots" in _example(_lesson("Several charts together"), "Add a fit line")[2]


@pytest.mark.parametrize("title, extra", [("Hard tricks", "web"), ("Numbers: lists and grids", "xarray")])
def test_an_example_that_needs_an_extra_says_so_first(title, extra):
    number, (intro, _) = next((i, part) for i, part in enumerate(_lesson(title)["parts"], 1) if f"simplydata[{extra}]" in part[0])
    assert number == 6 and intro.startswith("Leave this out, or first install the extra: pip install ")


def test_the_hexagon_texts_follow_the_real_colours():
    """With the usual colours the fullest hexagon is the lightest: the word, lesson 8 and the book say so."""
    marks = sdata.table(sdata.get_example("marks"))
    figure = sdata.chart(marks).draw_hexagon_bins(x="hours", y="height", with_bins=8).as_matplotlib()
    hexagons = next(c for axes in figure.axes for c in axes.collections if type(c).__name__ == "PolyCollection")
    counts = hexagons.get_array()
    red, green, blue, _ = hexagons.cmap(hexagons.norm([counts.min(), counts.max()])).T
    few, many = 0.2126 * red + 0.7152 * green + 0.0722 * blue
    plt.close("all")
    assert counts.max() > counts.min() and many > few + 0.3
    assert red[1] > 0.8 and green[1] > 0.8 and blue[1] < 0.4, "the fullest is yellow"
    texts = [sdata.Chart.draw_hexagon_bins.__doc__, _example(_lesson("Hard tricks"), "hexagons across")[2],
             re.sub(r'"\s+"', "", (ROOT / "docs" / "book" / "steps.py").read_text(encoding="utf-8")
                    .split("small hexagons: ")[1][:90])]
    for text in texts:
        assert "the lighter (yellower), the more" in text and "the darker, the more" not in text


# ---------------------------------------------------------------- findings of the last reading of the manual (30 Dec 2026)
def _all_comments(lesson):
    return " ".join([comment for _, steps in lesson["parts"] for _, comment in steps]
                    + [explain for _, explain in lesson["solutions"]])


def test_the_forecast_lesson_gives_the_mase_numbers_of_its_printout():
    comments = _example(_lesson(learn.FORECASTS_LESSON), "Four methods on the same held-back year")[2]
    said = comments[comments.index("MASE"):]
    printed = (ROOT / "docs" / "manual" / "output" / "lesson24_example4.txt").read_text(encoding="utf-8")
    numbers = re.findall(r"\d+\.\d+", said)
    assert numbers == ["0.693", "0.515", "1.38", "0.922"]
    assert all(number in printed for number in numbers)
    assert "smaller is better" in said


# what the programs of the lessons ask of R (the packages a word stops without), as a pattern in the code
NEEDS_R = {
    r'empty_cells="multiple imputation"': ("mice",), r"\.add_nmds\(|\.compare_profiles_of\(|\.draw_richness_curves\(": ("vegan",),
    r"\.add_clusters\(": ("cluster",), r"\.explain_survival\(": ("survival",),
    r'for_test="compare_survival"[^\n]*percents=': ("gsDesign", "powerSurvEpi"),
    r"\.fit_dose_response\(": ("drc",), r"\.find_model_averages_of\(": ("emmeans",),
    r"\.find_limits_of_agreement\(": ("BlandAltmanLeh", "DescTools"), r"\.draw_trade_off_curve\(|\.compare_accuracy\(": ("pROC",),
    r"\.find_reliability_of\(": ("psych",), r"\.find_trend_of\(": ("trend",), r"\.forecast\(|\.compare_forecasts_for\(": ("forecast",),
    r"\.check_steady_over_time\(": ("tseries", "urca"), r"for_percentile=": ("quantreg",), r"competing_with=": ("survival",),
    r"\.combine_studies\(": ("metafor",), r"\.add_diversity_columns\(|\.add_principal_coordinates\(|\.explain_profiles_of\(": ("vegan",),
    r"\.add_log_ratio_columns\(": ("zCompositions", "compositions"), r'measure="aitchison"': ("zCompositions",),
    r"of_kind=\"(?:randomised blocks|completely random)\"": ("agricolae",), r"\.make_random_assignments\(": ("blockrand",),
    r"\.compare_balanced_groups_of\(": ("WeightIt", "MatchIt", "cobalt"),
    r'\.compare_\w+\([^\n]*test_method="bayesian"': ("BayesFactor",), r'\.explain\([^\n]*test_method="bayesian"': ("rstanarm",),
}


@pytest.mark.parametrize("number", LESSON_NUMBERS)
def test_the_needs_r_box_names_every_package_the_lesson_needs(number):
    lesson = learn.LESSONS[number - 1]
    code = "\n".join([line for _, steps in lesson["parts"] for line, _ in steps] + [c for c, _ in lesson["solutions"]])
    code = re.sub(r"\n\s+(?=[a-z_]+=)", " ", code)  # a call written over two lines
    needed = {package for pattern, packages in NEEDS_R.items() if re.search(pattern, code) for package in packages}
    if number == 24:
        assert "forecast" in needed
    box = lesson.get("needs_r") or ""
    listed = set(re.findall(r'"(\w+)"', box.split("install.packages(")[-1])) if box else set()
    assert needed <= listed, f"lesson {number}: the box does not name {sorted(needed - listed)}"


def test_the_needs_r_boxes_are_whole_sentences():
    from simplydata import learn_days

    boxes = [lesson["needs_r"] for lesson in learn.LESSONS if lesson.get("needs_r")]
    for track in learn_days.TRACK_NAMES:
        boxes += [line for line in (learn_days.needs_r_line(learn_days.plan(track, day)) for day in range(1, 31)) if line]
    assert len(boxes) > 18
    for box in boxes:
        before, after = box.split(" For that, simplydata runs R's own code, the same code R users run. ")
        assert before.endswith(".") and re.search(r"\b(needs?|runs?|combines|counts|compare|finds)\b", before), before
        assert after.startswith("Install it once: ")


def test_chao1_finds_almost_no_unseen_gene_and_the_lesson_says_why():
    """Bias-corrected Chao1 by hand: genes seen + f1 (f1 - 1) / (2 (f2 + 1))."""
    table = sdata.table(sdata.get_example("resistome")).as_pandas()
    genes = table.loc[:, "blaTEM":"mcr1"]
    once, twice, seen = (genes == 1).sum(axis=1), (genes == 2).sum(axis=1), (genes > 0).sum(axis=1)
    chao1 = seen + once * (once - 1) / (2 * (twice + 1))
    assert once.sum() > 0 and twice.sum() > 0
    more = table["sample"][chao1 > seen].tolist()
    said = _lesson(learn.DIVERSITY_LESSON)["solutions"][0][1]
    assert "no gene is seen only once" not in said
    assert more == table["sample"][once >= 2].tolist() == ["FS5"] and "only sample FS5 gets one more gene (14 against 13)" in said
    assert (chao1[table["sample"] == "FS5"].item(), seen[table["sample"] == "FS5"].item()) == (14, 13)
    assert f"{chao1.mean():.1f}" == f"{seen.mean():.1f}" == "12.9" and "averages 12.9" in said


def test_the_map_of_the_resistome_names_the_two_samples_that_sit_elsewhere():
    table = sdata.table(sdata.get_example("resistome")).as_pandas()
    with_mcr1 = table.loc[table["mcr1"] > 0]
    assert len(with_mcr1) == 6 and list(with_mcr1.loc[with_mcr1["site"] == "harbour", "sample"]) == ["HB4"]
    assert set(table.loc[table["site"] == "hospital effluent", "sample"]) - set(with_mcr1["sample"]) == {"HE4"}
    comments = _example(_lesson(learn.MAKEUP_LESSON), "sit apart along PCo1")[2]
    assert "Five of the six hospital samples" in comments and "(HB4)" in comments and "(HE4)" in comments


def _figure_of(code, chart="chart"):
    space = {"__name__": "__main__"}
    lines = [line for line in code.splitlines() if ".save(" not in line]
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile("\n".join(lines), "<example>", "exec"), space)
    return space[chart].as_matplotlib()


def test_the_bars_of_the_days_absent_stand_around_their_numbers():
    axes = _figure_of(_example(_lesson("Distributions, chances"), "one bar for each number of days")[1]).axes[0]
    bars = [p for p in axes.patches if p.get_width() > 0.9]
    assert [round(p.get_x() + p.get_width() / 2, 6) for p in bars] == list(range(11))
    absent = sdata.table(sdata.get_example("school")).as_pandas()["days_absent"]
    assert [p.get_height() for p in bars] == pytest.approx([(absent == days).mean() for days in range(11)])
    plt.close("all")


def test_the_charts_of_the_lessons_can_be_read():
    figure = _figure_of(_example(_lesson("Risks, diagnostic"), "a forest plot")[1])
    figure.canvas.draw()
    assert "1" in [label.get_text() for label in figure.axes[0].get_xticklabels()], "a plain 1 on the ratio axis"
    figure = _figure_of(_example(_lesson(learn.CYCLES_LESSON), "The raw signal")[1])
    raw, slow = figure.axes[0].get_lines()[:2]
    assert raw.get_color() != slow.get_color()
    figure = _figure_of(_lesson("Statistics: averages")["solutions"][0][0])
    assert [text.get_text() for text in figure.axes[0].texts] == ["74.0", "68.5", "57.0"]
    plt.close("all")


def test_the_schools_that_differ_from_school_a_are_all_named(tmp_path, monkeypatch, capsys):
    code, said = _lesson("Models: explain")["solutions"][0]
    printed = _printed_by_lesson(code, tmp_path, monkeypatch, capsys)
    found = re.findall(r'school "School (\w)" against "School A": "marks" is [\d.]+ (higher|lower).*?\(p [=<] ([\d.]+)\)', printed)
    assert len(found) == 11
    higher = [s for s, way, p in found if way == "higher" and float(p) < 0.05]
    lower = [s for s, way, p in found if way == "lower" and float(p) < 0.05]
    rest = [s for s, _, p in found if float(p) >= 0.05]
    assert (higher, lower, rest) == (list("BDEHKL"), ["C"], list("FGIJ"))
    assert "schools B, D, E, H, K and L score higher than School A" in said and "School C scores lower" in said


@pytest.mark.parametrize("wrong", [
    "compare_before_and_after does the same", "it came from the depth", "Pearson's spurious correlation", "helps the weak and the strong", "month_name",
    "always leaves some error", "no few pupils", "Those are all the charts", "0 means no pattern at all", "run R's own code",
])
def test_sentences_that_were_wrong_do_not_come_back(wrong):
    text = " ".join(_all_comments(lesson) + " ".join(lesson["notes"]) + (lesson.get("needs_r") or "")
                    + "\n".join(line for _, steps in lesson["parts"] for line, _ in steps) for lesson in learn.LESSONS)
    assert wrong not in text


def test_an_empty_cell_in_a_printout_is_explained_where_it_comes_up_first():
    first = next(lesson for lesson in learn.LESSONS if "NaN" in _all_comments(lesson))
    assert first["title"] == learn.LESSONS[10]["title"]
    assert "is how an empty cell is printed" in _all_comments(first)
