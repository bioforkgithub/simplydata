"""The simplydata Exercise Book (docs/exercises/) stays right.

Manish 2026-12-02: a separate exercise book with only the questions; the answers in one Jupyter notebook per
chapter, run so that readers see the correct output. So:
- every answer cell of every notebook runs, in order, with today's simplydata;
- every answer cell has its stored output, and none of the stored outputs is an error;
- the book holds no answer code: no code blocks, and no simplydata word in it except the ones that open the data;
- the book and the notebooks match docs/make_exercise_book.py, so a question reads the same in both.
"""

import ast
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))

import make_exercise_book  # noqa: E402

BOOK = (ROOT / "docs" / "exercises" / "exercise_book.md").read_text(encoding="utf-8")
NOTEBOOKS = sorted((ROOT / "docs" / "exercises" / "answers").glob("*.ipynb"))


def _code_cells(path):
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]


@pytest.fixture
def quiet_place(tmp_path, monkeypatch):
    """No browser, no windows: matplotlib draws off screen, and saved files land in tmp_path."""
    import webbrowser

    import matplotlib

    matplotlib.use("Agg")
    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: True)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_one_notebook_per_chapter_with_ten_answers():
    assert [path.stem for path in NOTEBOOKS] == [chapter[0] for chapter in make_exercise_book.CHAPTERS]
    for path in NOTEBOOKS:
        assert len(_code_cells(path)) == 1 + 10  # the import, then one answer per exercise


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda path: path.stem)
def test_every_answer_runs(path, quiet_place):
    import matplotlib.pyplot as plt

    names = {"__name__": "__exercise_answers__"}
    for cell in _code_cells(path):
        # as Jupyter does: run the cell, then show its last line; a chart is drawn only when it is shown
        tree = ast.parse("".join(cell["source"]))
        last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        where = f"{path.name} cell {cell['id']}"
        exec(compile(tree, where, "exec"), names)
        if last is not None:
            shown = eval(compile(ast.Expression(last.value), where, "eval"), names)
            if hasattr(shown, "_repr_png_"):
                assert shown._repr_png_(), where
    plt.close("all")


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda path: path.stem)
def test_every_answer_has_its_output_stored(path):
    for cell in _code_cells(path)[1:]:
        assert cell["outputs"], f"{path.name} {cell['id']}: run the notebook so readers see the output"
        assert all(output["output_type"] != "error" for output in cell["outputs"]), f"{path.name} {cell['id']}"


def test_the_book_has_no_answers():
    assert "```" not in BOOK
    assert "import simplydata" in BOOK  # the one line every exercise starts with
    words = set(re.findall(r"\.(\w+)\(", BOOK))
    assert words <= {"get_example", "table"}, f"answer code in the book: {sorted(words - {'get_example', 'table'})}"


def test_the_book_starts_with_the_invitation():
    assert BOOK.startswith("# simplydata Exercise Book\n\n*Practise in any order you like")


def test_book_and_notebooks_match_their_source():
    assert BOOK == make_exercise_book._book()
    for number, (name, title, lesson, exercises) in enumerate(make_exercise_book.CHAPTERS, start=1):
        made = make_exercise_book._notebook(number, title, lesson, exercises)
        stored = json.loads((ROOT / "docs" / "exercises" / "answers" / f"{name}.ipynb").read_text(encoding="utf-8"))
        assert [(c["cell_type"], "".join(c["source"])) for c in stored["cells"]] == [
            (c["cell_type"], "".join(c["source"])) for c in made["cells"]
        ]
