"""The book "Understanding N Packages" (docs/make_book.py, docs/book/plan.py, docs/book/steps.py, programs/).

Every word of simplydata has one home program in the plan. A chapter is built when its programs and step texts are
written; the coverage tests of a pending chapter are skipped with the reason, so the test output says honestly which
chapters are not built yet. The programs use only simplydata words, no network, and are exactly what make_book.py
writes now (the drift test runs every built program).
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
sys.path.insert(0, str(ROOT / "docs" / "book"))

import plan  # noqa: E402
import steps  # noqa: E402
from simplydata import learn  # noqa: E402
from simplydata._underneath import UNDERNEATH  # noqa: E402
from simplydata.table import bayes_r  # noqa: E402

LEARN_KEYS = {k for _, keys in learn.GROUPS for k in keys}
PROGRAMS = ROOT / "programs"
BUILT = [c for c in plan.CHAPTERS if c.built]
NETWORK = ("socket", "urllib", "http", "requests", "ftplib", "smtplib", "telnetlib", "webbrowser", "clipboard",
           "pyperclip", "asyncio")


def _program_path(chapter, program) -> Path:
    return PROGRAMS / chapter.folder / f"{program.file}.py"


def _all_programs():
    return [(c, p) for c in BUILT for p in c.programs]


def _program_id(item) -> str:
    chapter, program = item
    return f"{chapter.folder}/{program.file}"


# ---------------------------------------------------------------- the plan
def test_every_word_is_in_exactly_one_program():
    placed: dict[str, list[str]] = {}
    for c in plan.CHAPTERS:
        for p in c.programs:
            for item in p.items:
                if item in LEARN_KEYS:
                    placed.setdefault(item, []).append(f"{c.folder}/{p.file}")
    missing = sorted(LEARN_KEYS - set(placed))
    twice = {k: v for k, v in placed.items() if len(v) > 1}
    assert not missing, f"words with no program in docs/book/plan.py: {missing}"
    assert not twice, f"words in more than one program: {twice}"


def test_every_item_of_the_plan_is_a_word_an_option_entry_or_a_docs_use():
    unknown = [item for c in plan.CHAPTERS for p in c.programs for item in p.items
               if item not in LEARN_KEYS and item not in UNDERNEATH and not item.startswith("doc:")]
    assert not unknown, f"items that are not words, option entries or doc: uses: {unknown}"


def test_each_word_is_in_its_home_chapter():
    wrong = []
    for c in plan.CHAPTERS:
        for p in c.programs:
            for item in p.items:
                if item in LEARN_KEYS:
                    home = plan.home_of(item)
                    if home != c.key:
                        wrong.append(f"{item}: home {home}, placed in {c.folder}")
    assert not wrong, "\n".join(wrong)


def test_every_r_option_entry_is_taught_in_an_r_chapter():
    in_r = {item for c in plan.CHAPTERS if c.key == "R" for p in c.programs for item in p.items}
    missing = [e.key for e in UNDERNEATH.values()
               if e.option and "R" in e.code and e.key not in in_r and e.word not in in_r]
    assert not missing, f"R option entries in no R chapter: {missing}"


def test_n_counts_the_packages_with_a_chapter():
    python, r = plan.packages_taught()
    assert plan.package_count() == len(python) + len(r)
    assert python == ["pandas", "Polars", "DuckDB", "seaborn", "matplotlib", "NumPy", "xarray", "SciPy",
                      "statsmodels", "patsy", "SymPy"]
    # the R packages are those simplydata runs: the table in docs/what_simplydata_handles.md, row by row
    text = (ROOT / "docs" / "what_simplydata_handles.md").read_text(encoding="utf-8")
    table = text.split("R packages that simplydata runs", 1)[1].split("\n\n", 2)[1]
    runs = set()
    for line in table.splitlines()[2:]:
        first = line.split("|")[1].replace("(comes with R)", "")
        runs |= {name.strip() for name in first.split(",")}
    assert set(r) == runs
    assert len(r) == len(runs)


def test_program_file_names_are_unique_and_plain():
    for c in plan.CHAPTERS:
        names = [p.file for p in c.programs]
        assert len(names) == len(set(names)), c.folder
        for n, name in enumerate(names, start=1):
            assert re.fullmatch(rf"{n:02d}_[a-z0-9_]+", name), name


# ---------------------------------------------------------------- the chapters that are built
@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_every_word_of_a_built_chapter_has_its_step_and_program(chapter):
    if not chapter.built:
        pytest.skip(f"chapter {chapter.number} ({chapter.title}) is not built yet: plan only, no steps or programs")
    for program in chapter.programs:
        key = f"{chapter.folder}/{program.file}"
        assert key in steps.PROGRAMS, f"no opening and 'What you learned' text for {key} in docs/book/steps.py"
        path = _program_path(chapter, program)
        assert path.exists(), f"{path} is missing: run python docs/make_book.py"
        text = path.read_text(encoding="utf-8")
        blocks = re.split(r"^# ---- Step \d+: .*$", text.split("# ---- What you learned")[0], flags=re.M)[1:]
        offset = 1 if steps.PROGRAMS[key].setup else 0
        for n, item in enumerate(program.items):
            assert item in steps.STEPS, f"{item} ({key}) has no entry in docs/book/steps.py"
            block = blocks[n + offset]
            if item in LEARN_KEYS:
                name = item.rpartition(".")[2]
                # a word such as show= is an option that many chart words share: its step writes it
                used = rf"\b{re.escape(name)}" if name.endswith("=") else rf"\.{re.escape(name)}\("
                assert re.search(used, block), f"step {n + offset + 1} of {key} does not use {item}"
            elif item.startswith("doc:"):  # a use from docs/what_simplydata_handles.md: its word and options, if named
                named = re.match(r"doc:(\w+)(?:\(([^)]*)\))?", item)
                if named and named.group(1) in _word_names():
                    assert re.search(rf"\.{re.escape(named.group(1))}\(", block), \
                        f"step {n + offset + 1} of {key} does not use {named.group(1)}"
                    for option in re.findall(r"\b(\w+)=", named.group(2) or ""):
                        assert re.search(rf"\b{option}=", block), f"step {n + offset + 1} of {key} does not write {option}="
            else:  # an option entry of UNDERNEATH: its step uses the word (when it has one) and writes the option
                entry = UNDERNEATH[item]
                if entry.word in LEARN_KEYS:
                    name = entry.word.rpartition(".")[2]
                    assert re.search(rf"\.{re.escape(name)}\(", block), \
                        f"step {n + offset + 1} of {key} does not use {entry.word}"
                for option in re.findall(r"\b(\w+)=", entry.option or entry.word):
                    assert re.search(rf"\b{option}=", block), f"step {n + offset + 1} of {key} does not write {option}="


def test_steps_has_no_text_for_words_outside_the_built_chapters():
    built_items = {item for c in BUILT for p in c.programs for item in p.items}
    built_programs = {f"{c.folder}/{p.file}" for c in BUILT for p in c.programs}
    assert set(steps.STEPS) <= built_items, sorted(set(steps.STEPS) - built_items)
    assert set(steps.PROGRAMS) == built_programs
    assert set(steps.CHAPTERS) == {c.folder for c in BUILT}


def _texts():
    found = [(k, s) for k, s in steps.STEPS.items()]
    found += [(f"{k} (setup)", t.setup) for k, t in steps.PROGRAMS.items() if t.setup]
    found += [(f"{k} (extra {n})", s) for k, t in steps.PROGRAMS.items() for n, s in enumerate(t.extra, start=1)]
    return found


@pytest.mark.parametrize("key, step", _texts(), ids=[k for k, _ in _texts()])
def test_each_step_text_is_short_and_plain(key, step):
    assert step.title and step.title[0].isupper() and not step.title.endswith(".")
    sentences = re.findall(r"[.!?](?:\s|$)", step.text.replace("...", ""))
    assert 1 <= len(sentences) <= 3, f"{key}: a step has one to three sentences ({len(sentences)})"
    assert step.job and step.job.endswith("."), key
    tree = ast.parse(step.code)  # the simplydata lines are Python on their own
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not names & {"pd", "np", "plt", "pandas", "numpy", "matplotlib", "print"}, key


@pytest.mark.parametrize("item", _all_programs(), ids=_program_id)
def test_a_program_has_at_most_15_steps(item):
    chapter, program = item
    text = _program_path(chapter, program).read_text(encoding="utf-8")
    count = len(re.findall(r"^# ---- Step \d+: ", text, flags=re.M))
    assert count <= 15
    if len(chapter.programs) > 1:
        assert count >= 5


def _word_names() -> set[str]:
    return {key.rpartition(".")[2] for key in LEARN_KEYS}


@pytest.mark.parametrize("item", _all_programs(), ids=_program_id)
def test_a_program_uses_only_simplydata_words(item):
    chapter, program = item
    text = _program_path(chapter, program).read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1 and isinstance(imports[0], ast.Import)
    assert [(a.name, a.asname) for a in imports[0].names] == [("simplydata", "sdata")]
    own = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    words = _word_names()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            assert node.id not in {"pd", "np", "plt", "pandas", "numpy", "matplotlib", "pl", "xr", "sp"}, node.id
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                # print() and range() are plain Python (range() counts the rows in a loop), not a package
                assert node.func.id in own | {"print", "range"}, \
                    f"{program.file}: {node.func.id}() is not a simplydata word"
            else:
                assert isinstance(node.func, ast.Attribute)
                assert node.func.attr in words, f"{program.file}: .{node.func.attr}() is not a simplydata word"
    code = "\n".join(line for line in text.splitlines() if not line.startswith("#"))
    for name in NETWORK:
        assert not re.search(rf"\b{name}\b", code), f"{program.file} names {name}"


def test_a_box_is_in_the_program_and_in_the_book():
    import make_book

    tex = make_book.TEX.read_text(encoding="utf-8")
    boxes = [(c, p, s) for c, p in _all_programs() for s in make_book.program_steps(c, p) if s.box]
    assert boxes, "the owner's box (program 1.2) is missing"
    for chapter, program, step in boxes:
        text = _program_path(chapter, program).read_text(encoding="utf-8")
        assert "\n".join(make_book._box_comment(step.box)) in text, program.file
        assert r"\begin{keyidea}" + make_book.rich(step.box) + r"\end{keyidea}" in tex, program.file


# ---------------------------------------------------------------- the files are what make_book.py writes now
@pytest.mark.parametrize("item", _all_programs(), ids=_program_id)
def test_program_matches_what_make_book_writes(item, request):
    import make_book

    chapter, program = item
    if chapter.key == "R":  # the R chapters run R: skipped where R or its packages are missing, except on CI with R
        request.getfixturevalue("needs_r")
        if chapter.folder == "r_bayesian":
            _need_r_packages(bayes_r.LIGHT_PACKAGES + bayes_r.HEAVY_PACKAGES)
    text, notebook = make_book.build_program(chapter, program, keep=False)
    written = _program_path(chapter, program).read_text(encoding="utf-8")
    assert written == text, f"programs/{chapter.folder}/{program.file}.py is out of date: run python docs/make_book.py"
    # Manish, 2026-11-30: every program also comes as a notebook, with the same comments in its cells
    beside = _program_path(chapter, program).with_suffix(".ipynb")
    assert beside.exists(), f"programs/{chapter.folder}/{program.file}.ipynb is missing: run python docs/make_book.py"
    written_notebook = beside.read_text(encoding="utf-8")
    # the cells (code, comments, headings) are the same on every job, with or without R, on every OS
    assert _without_outputs(written_notebook) == _without_outputs(notebook), \
        f"programs/{chapter.folder}/{program.file}.ipynb is out of date: run python docs/make_book.py"
    # Manish, 2026-12-09: what a step prints can depend on R (a word adds R's numbers, or a note when R is missing),
    # so the outputs are compared where they are written: the Linux rebuild with R (one builder, as for the manual);
    # 2026-12-10: and with the rebuild's Python, whose library versions (NumPy) the printed digits can depend on
    if not _is_the_builder():
        pytest.skip("outputs are written by the Linux rebuild with R and its Python; compared on the job that matches "
                    "it (Linux, SIMPLYDATA_REQUIRE_R=1, the Python of setup-simplydata); the code cells and the .py "
                    "file were compared here")
    assert written_notebook == notebook, \
        f"programs/{chapter.folder}/{program.file}.ipynb is out of date: run python docs/make_book.py"


def _without_outputs(text: str) -> list:
    """The notebook's cells with what each code cell printed taken out."""
    import json

    return [{k: v for k, v in c.items() if k != "outputs"} for c in json.loads(text)["cells"]]


def _need_r_packages(packages) -> None:
    """The Bayesian packages are not in the needs_r list (CI installs them in a step of their own)."""
    import os

    from simplydata._r import r_ready

    if not r_ready(packages):
        if os.environ.get("SIMPLYDATA_REQUIRE_R") == "1":
            pytest.fail(f"SIMPLYDATA_REQUIRE_R=1 but R or {', '.join(packages)} is missing")
        pytest.skip(f"needs R with {', '.join(packages)}")


def _is_the_builder() -> bool:
    """True on the job whose environment matches the rebuild that writes the book's outputs: Linux, R required, and
    the Python of .github/actions/setup-simplydata (rebuild-docs uses it). Every job still compares the code (the .py
    file and the notebook cells); only the printed outputs are compared here. The Python version matters because pip
    picks the library versions for it: on Python 3.11 pip installs NumPy 2.4.6 and SciPy 1.17.1 (the rebuild's
    Python 3.12 gets NumPy 2.5.5 and SciPy 1.18.1), and with them the empty cells of multiple imputation are filled
    in a little differently (r_more_models/02: 95 % CI 0.806 against the rebuild's 0.801, run 48453635286)."""
    import os

    action = Path(__file__).resolve().parents[1] / ".github" / "actions" / "setup-simplydata" / "action.yml"
    rebuild_python = re.search(r'python-version:\s*"([\d.]+)"', action.read_text(encoding="utf-8")).group(1)
    return (sys.platform.startswith("linux") and os.environ.get("SIMPLYDATA_REQUIRE_R") == "1"
            and f"{sys.version_info.major}.{sys.version_info.minor}" == rebuild_python)


def test_book_tex_is_current():
    import make_book

    written = make_book.TEX.read_text(encoding="utf-8")
    assert written == make_book.make(), "docs/book/understanding_packages.tex is out of date: run docs/make_book.py --tex"
    assert make_book.title() in written and make_book.SUBTITLE in written


# ---------------------------------------------------------------- final check, 2026-12-30: what the book says is true
def test_every_step_shows_its_code_in_the_book():
    """A step whose only line is a comment (# web.show_in_web_page()) had no code at all in the book."""
    import make_book

    empty = [f"{c.folder}/{p.file} step {n}" for c, p in _all_programs()
             for n, source in enumerate(make_book.program_code_by_step(c, p), start=1) if not source.strip()]
    assert not empty, empty


def test_the_front_matter_has_no_unfinished_sentence():
    import make_book

    if all(c.built for c in plan.CHAPTERS):
        assert "come next, in this order" not in make_book._front_matter()


def test_the_job_lines_name_who_does_the_job():
    """Reading a table is pandas' job in every chapter, and no package takes simplydata's own steps back."""
    import make_book

    wrong = []
    for c, p in _all_programs():
        for step in make_book.program_steps(c, p):
            who = make_book._job_line(c, step).split(" job: ")[0]
            if step.job.startswith("reading a table from a file") and "Polars" not in step.job and who != "pandas":
                wrong.append(f"{c.folder}/{p.file}: {who} reads the table")
    assert not wrong, "\n".join(wrong)
    own = [key for key in steps.STEPS
           if key.rpartition(".")[2] in ("undo", "redo", "show_steps", "start_again", "say_what_it_shows")]
    assert own and not [key for key in own if not steps.STEPS[key].own]
    for key, who in {"show_when_pointing": "plotly", "draw_smooth_line": "statsmodels", "block.save": "xarray",
                     "grid.find_determinant": "SciPy", "table.find_median_of": "pandas"}.items():
        assert steps.STEPS[key].who == who, key


def test_a_unit_in_a_chart_label_is_the_unit_of_the_practice_table():
    from simplydata.data import EXAMPLES

    unit = re.search(r'"wind_speed", labelled="Wind \((.+?)\)"', steps.STEPS["add_third_y"].code).group(1)
    assert EXAMPLES["weather"][1]["wind_speed"].endswith(f"in {unit}")


def _chart_of(key: str, name: str, setup: str):
    """Run the code of a step on its practice table (nothing is saved) and give back its chart."""
    import simplydata as sdata

    space = {"sdata": sdata}
    for code in (setup, steps.STEPS[key].code):
        exec(re.sub(r'\n\w+\.save\(".*?"\)', "", code), space)
    return space[name]


def test_the_area_step_draws_the_total_of_each_day():
    import simplydata as sdata

    axes = _chart_of("draw_area", "area", 'table = sdata.get_example("fruit")').as_matplotlib().axes[0]
    top: dict = {}
    for band in axes.collections:
        for path in band.get_paths():
            for x, y in path.vertices:
                top[round(float(x))] = max(top.get(round(float(x)), 0), float(y))
    fruit = sdata.get_example("fruit")
    sold = {day: fruit.make_copy().keep_rows_where("day", is_equal_to=day).find_total_of("count")
            for day in ("Mon", "Tue", "Wed", "Thu", "Fri")}
    assert [t.get_text() for t in axes.get_xticklabels()] == list(sold)
    assert [top[i] for i in range(5)] == list(sold.values())


def test_the_arrow_step_draws_inside_the_chart():
    """The arrow stood at 55 on an axis that ends near 52, so neither it nor its word was in the picture."""
    setup = 'table = sdata.get_example("fruit")\n' + steps.STEPS["draw_rectangle"].code
    figure = _chart_of("draw_arrow", "shapes", setup).as_matplotlib()
    figure.canvas.draw()
    axes = figure.axes[0]
    words = [t for t in axes.findobj(lambda a: hasattr(a, "get_text")) if t.get_text() == "dearer"]
    assert words
    box, inside = words[0].get_window_extent(), axes.get_window_extent()
    assert inside.y0 < box.y0 and box.y1 < inside.y1 and inside.x0 < box.x0 and box.x1 < inside.x1


# ---------------------------------------------------------------- the check of chapters 8 to 21 (2026-12-30)
def _from_scipy_on() -> list:
    folders = [c.folder for c in plan.CHAPTERS]
    return [(c, p) for c, p in _all_programs() if folders.index(c.folder) >= folders.index("scipy")]


@pytest.mark.parametrize("item", _all_programs(), ids=_program_id)
def test_a_made_up_table_is_called_made_up_at_its_first_use(item):
    """The trials of the "bcg" table are made up; the book gave their combined answer as a real vaccine's."""
    import make_book
    from simplydata.data import EXAMPLES

    seen = set()
    for step in make_book.program_steps(*item):
        for name in re.findall(r'get_example\("(\w+)"\)', step.code):
            if name not in seen and re.search(r"made[- ]up", str(EXAMPLES[name]), flags=re.I):
                assert re.search(r"made-up", step.text, flags=re.I), f"{step.title}: say that {name} is made up"
            seen.add(name)


@pytest.mark.parametrize("item", _from_scipy_on(), ids=_program_id)
def test_a_step_that_draws_has_its_picture_in_the_book(item):
    import make_book

    chapter, program = item
    for n, step in enumerate(make_book.program_steps(chapter, program), start=1):
        if re.search(r"\.(draw_\w+|check_model_of)\(", step.code):
            names = re.findall(r'\.save\("(\w+)\.png"\)', step.code)
            assert names, f"{step.title}: it draws, but saves no picture"
            for name in names:
                assert (make_book.FIGURES / f"{chapter.folder}_{program.file}_step{n:02d}_{name}.pdf").exists()


def test_no_program_compares_make_up_on_raw_read_counts():
    """With totals from 1,285 to 59,389 reads the first axis of the map followed the totals, not the make-up.
    (Plants counted in a plot, as in the SciPy chapter, are real amounts: there raw counts are right, as the note says.)"""
    import make_book

    warned = [f.name for f in (make_book.OUTPUT / "r_ecology").rglob("*.txt")
              if "very different totals" in f.read_text(encoding="utf-8")]
    assert not warned
