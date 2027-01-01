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


def test_no_cell_shows_an_error_of_the_install_line():
    """The notebook of 0.4.3 was made before 0.4.3 was on PyPI and kept pip's "No matching distribution found"."""
    for cell in NOTEBOOK["cells"]:
        said = json.dumps(cell.get("outputs", []))
        assert "ERROR:" not in said and "No matching distribution" not in said
    install = next(cell for cell in NOTEBOOK["cells"] if "".join(cell["source"]).startswith("%pip"))
    assert install["outputs"] == []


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


def _chain(word):
    return next(chain for chain in CHAINS if word in chain["job"])


def test_the_version_comes_from_the_library():
    from simplydata import __version__

    source = (ROOT / "docs" / "make_chaining_book.py").read_text(encoding="utf-8")
    assert "simplydata 0." not in source and "simplydata>=0." not in source
    assert f"simplydata {__version__}." in make_chaining_book.FOOT


def test_empty_sales_are_filled_with_the_median_of_their_own_shop():
    import simplydata as sdata

    code = _chain("sales change")["code"].split(".start_chart()")[0] + ")"
    with contextlib.redirect_stdout(io.StringIO()):
        made = eval(code.strip(), {"sdata": sdata}).as_pandas()
    shop = sdata.get_example("shop").as_pandas().astype({"sales": float})
    own = shop.groupby("shop")["sales"].transform("median")
    assert made.groupby("shop")["sales"].sum().to_dict() == \
        shop["sales"].fillna(own).groupby(shop["shop"]).sum().to_dict()


def test_the_island_grid_is_not_called_a_map():
    """Each row of the grid is one step east, so the picture is turned against a real map, and the text says so."""
    import simplydata as sdata

    first_row = sdata.get_example("island").as_pandas().head(15)
    assert first_row["east"].nunique() == 1 and first_row["north"].is_monotonic_increasing
    read = _chain("island")["read"]
    assert "becomes a map" not in read
    assert "Each row is one step further east" in read


def test_the_two_pupils_left_out_of_chain_8_are_told():
    import simplydata as sdata

    school = sdata.get_example("school").as_pandas()
    assert len(school) == 180 and (school["hours"] <= 1).sum() == 2
    assert f"r is {school['hours'].corr(school['marks']):.2f}" in _chain("study longer")["read"]
