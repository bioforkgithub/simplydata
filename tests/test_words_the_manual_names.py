"""What the manual and the texts of the words say about simplydata is true: calls in the chapters run, words that are
named exist, solve_for() says rightly whether its answer fits, and R functions that are named exist in R."""

import inspect
import re
from pathlib import Path

import numpy as np
import pytest
from scipy import linalg

import simplydata as sdata
from simplydata._errors import SimplydataError

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "docs" / "manual"
CHAPTERS = [MANUAL / "ideas.tex", *sorted(MANUAL.glob("from_*.tex"))]


# ------------------------------------------------------------------ the row steps in "From SymPy to simplydata"
def _row_steps():
    text = (MANUAL / "from_sympy.tex").read_text(encoding="utf-8").replace("\\_", "_")
    return dict(re.findall(r'\\code\{"(swap|multiply|add|reorder)"\}\s*\(\\code\{([^}]*)\}\)', text))


@pytest.mark.parametrize("step, answer", [
    ("swap", [["2", "1", "0"], ["1", "2", "3"], ["2", "5", "1"]]),
    ("multiply", [["1", "2", "3"], ["2/3", "1/3", "0"], ["2", "5", "1"]]),
    ("add", [["1", "2", "3"], ["2", "1", "0"], ["0", "1", "-5"]]),
    ("reorder", [["2", "5", "1"], ["1", "2", "3"], ["2", "1", "0"]])])
def test_the_row_steps_of_the_sympy_chapter_do_what_it_says(step, answer):
    pytest.importorskip("sympy")
    grid = sdata.number_grid([[1, 2, 3], [2, 1, 0], [2, 5, 1]], exactly=True)
    options = eval(f"dict({_row_steps()[step]})")
    done = grid.do_row_step(step, **options)
    assert [[str(x) for x in row] for row in done.as_sympy().tolist()] == answer


# ------------------------------------------------------------------ table words in the hand-written chapters
@pytest.mark.parametrize("chapter", CHAPTERS, ids=lambda p: p.name)
def test_every_table_word_a_chapter_names_exists(chapter):
    text = chapter.read_text(encoding="utf-8").replace("\\_", "_")
    unknown = sorted({w for w in re.findall(r'(?<!")\btable\.(\w+)', text) if not hasattr(sdata.Table, w)})
    assert not unknown, unknown


# ------------------------------------------------------------------ texts about words that have gone
def test_no_text_says_that_an_option_that_stopped_still_works():
    source = ROOT / "src" / "simplydata"
    found = [p.name for p in source.rglob("*.py") if re.search(r"unless\s+degrees=True", p.read_text(encoding="utf-8"))]
    assert not found, found


@pytest.mark.parametrize("other", [[[1.0, 2.0], [3.0, 4.0]], [1.0, 2.0]])
def test_the_at_sign_names_words_that_exist(other):
    grid = sdata.number_grid([[1.0, 2.0], [3.0, 4.0]])
    with pytest.raises(SimplydataError) as stopped:
        grid @ np.array(other)
    said = str(stopped.value)
    assert "planned" not in said
    owners = {"numbers": sdata.Numbers, "grid": sdata.NumberGrid, "block": sdata.NumberBlock}
    named = re.findall(r"\b(numbers|grid|block)\.(\w+)\(", said)
    assert named and all(hasattr(owners[o], w) for o, w in named), said


def test_no_text_promises_a_word_for_a_version():
    texts = [inspect.getdoc(getattr(c, n)) or "" for c in (sdata.Numbers, sdata.NumberGrid, sdata.NumberBlock)
             for n in dir(c) if not n.startswith("_")]
    assert not [t[:80] for t in texts if re.search(r"\bplanned for\b", t)]


# ------------------------------------------------------------------ solve_for: whether the answer fits
FITS, ONLY, CLOSEST = "It fits every equation", "it is the only x that does", "No x fits every equation"


@pytest.mark.parametrize("scale", [1.0, 1e-9, 1e9])
@pytest.mark.parametrize("a, b, said, not_said", [
    ([[1, 0], [0, 1], [1, 1]], [1, 2, 3], [FITS, ONLY], [CLOSEST]),
    ([[1, 0], [0, 1], [1, 1]], [1, 2, 4], [CLOSEST], [FITS]),
    ([[1, 1, 1], [1, 1, 1]], [1, 2], [CLOSEST], [FITS]),
    ([[1, 1]], [2], [FITS], [ONLY, CLOSEST])])
def test_solve_for_says_whether_x_fits(a, b, said, not_said, scale, capsys):
    a, b = np.array(a, float), np.array(b, float) * scale
    x = sdata.number_grid(a).solve_for(b)
    assert np.array_equal(x.as_numpy(), linalg.lstsq(a, b)[0])
    out = capsys.readouterr().out
    assert all(s in out for s in said) and not any(s in out for s in not_said), out


def test_solve_for_says_for_how_many_columns_of_b_it_fits(capsys):
    sdata.number_grid([[1, 0], [0, 1], [1, 1]]).solve_for([[1, 1], [2, 2], [3, 4]])
    assert "It fits every equation for 1 of the 2 columns of b" in capsys.readouterr().out


def test_solve_for_does_not_guess_when_rounding_hides_it(capsys):
    sdata.number_grid([[1e-9, 0], [0, 1e9], [1e-9, 0]]).solve_for([1e-9, 2e9, 2e-9])
    out = capsys.readouterr().out
    assert "cannot be said" in out and FITS not in out and CLOSEST not in out


# ------------------------------------------------------------------ R functions named in the texts
# "ageadjust." is cut by a line of the code ("epitools::ageadjust." "direct()"); lme4 registers influence() as a method
# of the function in R's stats package, so it is there but not among the exports
R_ALLOWED = {"epitools::ageadjust", "lme4::influence"}


def test_every_r_function_named_in_the_texts_exists(needs_r):
    from simplydata._r import _start, r_ready

    ro = _start()
    names = set()
    for path in [*(ROOT / "src" / "simplydata").rglob("*.py"), *CHAPTERS]:
        text = path.read_text(encoding="utf-8").replace("\\_", "_")
        names |= {(p, f.rstrip(".")) for p, f in re.findall(r"\b([A-Za-z][A-Za-z0-9.]*)::([A-Za-z_][\w.]*)", text)}
    exports, missing, looked_up = {}, [], 0
    for package, function in sorted(names):
        if package not in exports:  # packages that are only named, not used, need not be installed
            exports[package] = r_ready((package,)) and set(ro.r(
                f'c(getNamespaceExports("{package}"), suppressWarnings(data(package = "{package}"))$results[, "Item"], '
                f'if ("{package}" == "base") ls(baseenv(), all.names = TRUE))'))
        if exports[package]:
            looked_up += 1
            if function not in exports[package] and f"{package}::{function}" not in R_ALLOWED:
                missing.append(f"{package}::{function}")
    assert looked_up > 400
    assert not missing, missing
