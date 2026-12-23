"""The chaining book (docs/chaining/) stays right: every chain runs with today's simplydata, the stored outputs hold no
error, and the notebook has the same chains as its source, docs/make_chaining_book.py."""

import ast
import contextlib
import io
import json
import sys
from pathlib import Path

import pytest

from simplydata import SimplydataError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))

import make_chaining_book  # noqa: E402

CHAINS = [chain for _, _, chains in make_chaining_book.SECTIONS for chain in chains]
NOTEBOOK = json.loads((ROOT / "docs" / "chaining" / "chaining_commands.ipynb").read_text(encoding="utf-8"))
CELLS = [cell for cell in NOTEBOOK["cells"] if "chain" in cell["metadata"]]


def test_the_notebook_has_the_chains_of_its_source():
    assert ["".join(cell["source"]) for cell in CELLS] == [make_chaining_book.code_of(chain) for chain in CHAINS]


def test_every_chain_has_its_output_stored():
    for cell in CELLS:
        assert cell["outputs"], cell["metadata"]["chain"]
        assert all(output["output_type"] != "error" for output in cell["outputs"]), cell["metadata"]["chain"]


def test_the_pdf_is_there():
    assert (ROOT / "docs" / "chaining" / "chaining_commands.pdf").read_bytes().startswith(b"%PDF")


@pytest.mark.parametrize("number", range(1, len(CHAINS) + 1))
def test_every_chain_runs(number, request, no_browser):
    import matplotlib.pyplot as plt

    import simplydata as sdata

    chain = CHAINS[number - 1]
    if chain.get("r"):
        request.getfixturevalue("needs_r")
    # the last line is the chain: run it as Jupyter does, and draw the chart when the chain ends in one
    tree = ast.parse(chain["code"].strip())
    last = ast.Expression(tree.body.pop().value)
    names = {"sdata": sdata}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(tree, f"chain {number}", "exec"), names)
        if chain.get("stops"):
            with pytest.raises(SimplydataError):
                eval(compile(last, f"chain {number}", "eval"), names)
        else:
            shown = eval(compile(last, f"chain {number}", "eval"), names)
            assert shown is not None
            if hasattr(shown, "_repr_png_"):
                assert shown._repr_png_()
    plt.close("all")
