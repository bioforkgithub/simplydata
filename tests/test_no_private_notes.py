"""No text a user can see holds a note meant for the people who make simplydata: who approved a name and when, the
number of a batch of work, the section of a plan. Such notes belong in the comments of the code."""

import ast
import re
import runpy
from pathlib import Path

import pytest

from simplydata import learn

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "simplydata"
NOTE = re.compile(
    r"\bManish\b(?! Prakash)|\bapproved\b|\b(?:his|her|owner's) approval\b|\bowner(?:'s)?\s+decision|\bbatch(?:es)?\s+\d+"
    r"|\b(?:numbers|charts|tables|statistics)\s+phase\b|\breflex\s+names\b|\bfamilies\s+for\s+100\b"
    r"|\bplan\s+(?:section\s+)?\d+\.\d|\b(?:book|matplotlib)\s+gaps\b|\breal-chains\b|\bmissing-pieces\b"
    r"|\bNumPy\s+brief\b|\bchain\s+sweep\b|\bsyntax\s+register\b|\(decision\s+\d+\)|\bBOOK_GAPS\w*|\bG1\d\b"
    r"|\bNumPy\s+gaps\b|\(J\d+\)|,\s*J\d+\)", re.I)
PUBLIC = {key.rpartition(".")[2] for key in learn._all_keys()}


def _texts(path):
    """(line, text) of each string a user can meet: messages, help tables, the texts the documents are made from, the
    docstrings of the public words and of every class. Docstrings of modules and inner functions are for readers of the
    code."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    inner = set()
    if path != SOURCE / "__init__.py" and ast.get_docstring(tree) is not None:
        inner.add(id(tree.body[0].value))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name not in PUBLIC:
            if ast.get_docstring(node) is not None:
                inner.add(id(node.body[0].value))
    return [(node.lineno, node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in inner]


@pytest.mark.parametrize("text", [
    "undo() took back (reflex names #21, approved by Manish 2026-12-02).", "(numbers phase, batch 4)",
    "Batch 29 (SymPy's kinds of matrix)", "(owner's decision, 2026-12-01)", "(families for 100 %)", "(book gaps, batch C)",
    "The NumPy words of plan section 2.4", "block.find_average(over=) (NumPy gaps B5)", "of a grid (J3)"])
def test_the_pattern_finds_the_notes_that_were_there(text):
    assert NOTE.search(text)


@pytest.mark.parametrize("text", ["Manish Prakash Victor", "2026-12-25", "each gap is filled", "the zero phase filter",
                                  "size, phase, real part", "a batch of cakes"])
def test_the_pattern_leaves_ordinary_text_alone(text):
    assert not NOTE.search(text)


def test_no_text_of_the_package_holds_a_private_note():
    found = [f"{path.relative_to(SOURCE).as_posix()}:{line}: {text[max(0, m.start() - 40):m.end() + 40]!r}"
             for path in sorted(SOURCE.rglob("*.py")) for line, text in _texts(path) for m in NOTE.finditer(text)]
    assert not found, "\n".join(found)


def test_no_chapter_written_by_hand_holds_a_private_note():
    pages = [ROOT / "README.md", *sorted((ROOT / "docs" / "manual").glob("from_*.tex")), ROOT / "docs" / "manual" / "ideas.tex"]
    found = [f"{page.name}: {line[:300]}" for page in pages for line in page.read_text(encoding="utf-8").splitlines()
             if NOTE.search(line)]
    assert not found, "\n".join(found)


@pytest.mark.parametrize("script", ["make_manual.py", "make_method_basis.py", "make_cheat_sheet.py"])
def test_no_document_made_from_the_code_holds_a_private_note(script):
    made = runpy.run_path(str(ROOT / "docs" / script))["make"]()
    lines = [line for line in made.splitlines() if NOTE.search(line)]
    assert not lines, "\n".join(line[:300] for line in lines)
