"""The "Open in Colab" first steps (docs/colab/first_steps.ipynb) stay right.

It is linked from every launch email and post, so a newcomer's first click must work:
- every cell runs, in order, with today's simplydata (the %pip cell is skipped: the code under test is this repo's);
- no word in it prints a note that it is now called something else;
- it uses only simplydata words, as the book's programs do (tests/test_book.py);
- every code cell that shows something has its stored output (the chart too), and none is an error, so it reads well
  on GitHub.
"""

import ast
import json
from pathlib import Path

from simplydata import learn

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "docs" / "colab" / "first_steps.ipynb"
INSTALL = '%pip install -q "simplydata>=0.3.0"'
COLAB = "https://colab.research.google.com/github/bioforkgithub/simplydata/blob/main/docs/colab/first_steps.ipynb"


def _cells():
    return json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]


def _code_cells():
    """The code cells after the install cell, which must come first."""
    code = [cell for cell in _cells() if cell["cell_type"] == "code"]
    assert "".join(code[0]["source"]) == INSTALL
    return code[1:]


def test_it_opens_with_the_colab_badge_and_the_privacy_note():
    first, privacy = ("".join(cell["source"]) for cell in _cells()[:2])
    assert COLAB in first
    assert "do not upload your own sensitive data" in privacy and "sends nothing anywhere" in privacy


def test_every_cell_runs(tmp_path, monkeypatch, capsys):
    import matplotlib.pyplot as plt

    monkeypatch.chdir(tmp_path)
    names = {"__name__": "__colab_first_steps__"}
    for cell in _code_cells():
        # as Jupyter does: run the cell, then show its last line; a chart is drawn only when it is shown
        tree = ast.parse("".join(cell["source"]))
        last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        where = f"first_steps.ipynb cell {cell['id']}"
        exec(compile(tree, where, "exec"), names)
        if last is not None:
            shown = eval(compile(ast.Expression(last.value), where, "eval"), names)
            if hasattr(shown, "_repr_png_"):
                assert shown._repr_png_(), where
    plt.close("all")
    out = capsys.readouterr().out
    assert "is now called" not in out, out


def test_it_uses_only_simplydata_words():
    words = {key.rpartition(".")[2] for _, keys in learn.GROUPS for key in keys}
    tree = ast.parse("\n".join("".join(cell["source"]) for cell in _code_cells()))
    imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1 and [(a.name, a.asname) for a in imports[0].names] == [("simplydata", "sdata")]
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            assert node.id not in {"pd", "np", "plt", "pandas", "numpy", "matplotlib", "pl", "xr", "sp"}, node.id
        if isinstance(node, ast.Call):
            assert isinstance(node.func, ast.Attribute), f"{ast.unparse(node.func)}() is not a simplydata word"
            assert node.func.attr in words, f".{node.func.attr}() is not a simplydata word"


def test_every_cell_has_its_output_stored():
    for cell in _code_cells():
        if isinstance(ast.parse("".join(cell["source"])).body[-1], ast.Expr):  # a cell that shows something
            assert cell["outputs"], f"{cell['id']}: run the notebook so readers see the output"
        assert all(output["output_type"] != "error" for output in cell["outputs"]), cell["id"]
    assert any("image/png" in output.get("data", {}) for cell in _code_cells() for output in cell["outputs"])
