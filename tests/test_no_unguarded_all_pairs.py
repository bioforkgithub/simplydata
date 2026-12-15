"""Guard: no new calculation that grows with all pairs of rows (or rows x resamples) without the memory guard.

A distance for every pair of rows, a cross join, an outer product or a bootstrap with all its resamples at once can
fill the computer's memory on a big table. simplydata's memory guard (src/simplydata/_memory_guard.py) stops such a
word with a plain sentence before it starts (need_memory), or hands SciPy the resamples in batches (batch=).

This test reads the source (ast, nothing is run) and finds every call that can grow that way:

* Python: pdist, cdist, squareform, linkage, cophenet, optimal_leaf_ordering, np.outer / <ufunc>.outer, np.kron,
  x[:, None] - x[None, :] (also np.newaxis and x[..., None]), how="cross", stats.bootstrap, stats.power,
  permutation_test, monte_carlo_test, PermutationMethod, MonteCarloMethod, BootstrapMethod, theilslopes,
  RBFInterpolator, wasserstein_distance_nd, multiscale_graphcorr, geometric_discrepancy, goodness_of_fit,
  sobol_indices (also when imported by name, with or without `as`);
* R code (any string that is not a sentence for people: docstrings and what is given to print(), an error, need_r()
  or a what=/python_note= option are left out): stats::dist, vegdist, cmdscale, metaMDS, adonis2, betadisper,
  anosim, simper, mantel, protest, dnearneigh, silhouette, dbrda, capscale.

Each one is guarded when its own resampling call has batch=batch_for(...) (or a name set from batch_for(...)), or
when need_memory( is called on an earlier line of the same top-level function or method. Every place not guarded
yet is in ALLOWLIST with a one-line reason.
The list may only shrink: a new unguarded place fails the test, and a listed place that is now guarded (or gone)
fails it too until it is taken off the list.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "src" / "simplydata"
SKIPPED_FOLDERS = ("_underneath",)  # example programs of the parent libraries, not simplydata's words

# Calls found by their own name (written as name(...) or something.name(...))
PYTHON_NAMES = {
    "pdist", "cdist", "squareform", "linkage", "cophenet", "optimal_leaf_ordering", "kron", "permutation_test",
    "monte_carlo_test", "PermutationMethod", "MonteCarloMethod", "BootstrapMethod", "theilslopes", "RBFInterpolator",
    "wasserstein_distance_nd", "multiscale_graphcorr", "geometric_discrepancy", "goodness_of_fit", "sobol_indices",
}
# Names too common to find alone: only as stats.<name>(...) or imported from SciPy by name
ATTRIBUTE_ONLY = {"bootstrap", "power"}
# The calls that take batch= themselves (SciPy's resampling): batch=batch_for(...) on the call guards them
BATCH_NAMES = {"bootstrap", "permutation_test", "monte_carlo_test", "PermutationMethod", "MonteCarloMethod",
               "BootstrapMethod", "power"}
# Words for people (sentences, help), not R code: strings given to these calls and options are not scanned
SENTENCE_CALLS = {"print", "SimplydataError", "warn", "choice_error", "need_r", "_b", "_ref"}
R_RUNNERS = {"r_call", "_call"}  # their first value is R code; the values after it are sentences (what=)
SENTENCE_KEYWORDS = {"what", "python_note", "source", "note_words", "example", "hint"}
R_PATTERNS = {
    "stats::dist": r"(?<![\w.:])(?:stats::)?dist\s*\(", "vegdist": r"\bvegdist\s*\(", "cmdscale": r"\bw?cmdscale\s*\(",
    "metaMDS": r"\bmetaMDS\s*\(", "adonis2": r"\badonis2\s*\(", "betadisper": r"\bbetadisper\s*\(",
    "anosim": r"\banosim\s*\(", "simper": r"\bsimper\s*\(", "mantel": r"\bmantel\s*\(", "protest": r"\bprotest\s*\(",
    "dnearneigh": r"\bdnearneigh\s*\(", "silhouette": r"\bsilhouette\s*\(",
    # review of memory batch 3: constrained ordination on distances keeps n x n matrices
    "dbrda": r"\bdbrda\s*\(", "capscale": r"\bcapscale\s*\(",
}

# Places not guarded yet: "file::function::what" -> why. It may only shrink (memory batch 3 took 15 off and
# memory batch 2 the 28 after it; memory batch 5 adds the size check of make_pair_table_with).
ALLOWLIST = {
    'numbers/more_number_words.py::MoreNumberWords.make_pair_table_with::kron':
        'the size is the product of the two lists the user gives on purpose; the general size check is memory batch 5 '
        '(item 18)',
    'numbers/more_number_words.py::MoreNumberWords.make_pair_table_with::outer':
        'the size is the product of the two lists the user gives on purpose; the general size check is memory batch 5 '
        '(item 18)',
    'table/imputation_more.py::mice_data::x[:, None] - x[None, :]':
        'not all pairs: statsmodels impute_pmm (copied with stable sorts) compares each empty cell with only its '
        '2 x 5 nearest candidates, so the array is empty cells x 10',
    'table/patterns.py::<module>::vegdist':
        'R code pieces (MEASURE_R) only shown in printed sentences; the R code that runs vegdist comes from '
        'community_r.distance_code, which checks the memory first (memory batch 3)',
}


def _source_files():
    for path in sorted(SOURCE.rglob("*.py")):
        relative = path.relative_to(SOURCE).as_posix()
        if not relative.startswith(SKIPPED_FOLDERS):
            yield relative, path


def _call_name(func) -> str:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _adds_axis(item) -> bool:
    """None or np.newaxis inside an index."""
    return (isinstance(item, ast.Constant) and item.value is None) or (
        isinstance(item, ast.Attribute) and item.attr == "newaxis")


def _has_none_index(node) -> bool:
    """x[:, None], x[None, :], x[:, np.newaxis] or x[..., None]: a subscript that adds an axis."""
    if not isinstance(node, ast.Subscript):
        return False
    index = node.slice
    items = index.elts if isinstance(index, ast.Tuple) else [index]
    return any(_adds_axis(item) for item in items)


def _string_text(node) -> str:
    """The literal text of a string or f-string (the {...} parts left out)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
    return ""


def _imported(tree) -> dict:
    """{local name: name} for every listed name imported from SciPy or NumPy by name, with or without `as`
    (from scipy.stats import bootstrap; from scipy.cluster.hierarchy import linkage as make_tree)."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] in ("scipy", "numpy"):
            for alias in node.names:
                if alias.name in PYTHON_NAMES | ATTRIBUTE_ONLY:
                    out[alias.asname or alias.name] = alias.name
    return out


def _what_python(node, imported) -> str | None:
    """What all-pairs (or rows x resamples) call this node is, or None."""
    if isinstance(node, ast.Call):
        func = node.func
        name = _call_name(func)
        if isinstance(func, ast.Name):
            if name in imported:
                return imported[name]
            if name in PYTHON_NAMES:
                return name
        elif isinstance(func, ast.Attribute):
            if name in PYTHON_NAMES:
                return name
            owner = func.value.attr if isinstance(func.value, ast.Attribute) else getattr(func.value, "id", "")
            if name in ATTRIBUTE_ONLY and owner == "stats":
                return name  # stats.bootstrap(...), stats.power(...)
            if name == "outer":  # np.outer, np.subtract.outer, or a NumPy ufunc held in a name (func.outer)
                return "outer"
        if any(k.arg == "how" and isinstance(k.value, ast.Constant) and k.value.value == "cross"
               for k in node.keywords):
            return 'how="cross"'
    if isinstance(node, ast.BinOp) and _has_none_index(node.left) and _has_none_index(node.right):
        return "x[:, None] - x[None, :]"
    return None


def _sentences(tree) -> set:
    """ids of the string nodes that are words for people, not code: docstrings, and everything given to print(),
    an error or a warning, or to a what=/python_note=/source=/note_words=/example= option."""
    out = set()

    def mark(node):
        out.update(id(n) for n in ast.walk(node))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                mark(first)
        if isinstance(node, ast.Call):
            if _call_name(node.func) in SENTENCE_CALLS:
                mark(node)
            if _call_name(node.func) in R_RUNNERS:
                for value in node.args[1:]:
                    mark(value)
            for keyword in node.keywords:
                if keyword.arg in SENTENCE_KEYWORDS:
                    mark(keyword.value)
    return out


def _what_r(node, sentences) -> list:
    """The R functions called in a string that is not a sentence (any R code, "<-" or not)."""
    if id(node) in sentences:
        return []
    text = _string_text(node)
    return [name for name, pattern in R_PATTERNS.items() if re.search(pattern, text)] if text else []


def _batch_names(function) -> set:
    """Names assigned in the function from an expression that calls batch_for... (batch = batch_for(n))."""
    out = set()
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and any(isinstance(n, ast.Call) and _call_name(n.func).startswith(
                "batch_for") for n in ast.walk(node.value)):
            out.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return out


def _guarded_by_batch(node, imported, batch_names) -> bool:
    """batch=batch_for(...) on the resampling call itself (or batch=<a name set from batch_for(...)>)."""
    if not isinstance(node, ast.Call):
        return False
    name = _call_name(node.func)
    if imported.get(name, name) not in BATCH_NAMES:
        return False
    for keyword in node.keywords:
        value = keyword.value
        if keyword.arg == "batch" and ((isinstance(value, ast.Call) and _call_name(value.func).startswith(
                "batch_for")) or (isinstance(value, ast.Name) and value.id in batch_names)):
            return True
    return False


def _need_memory_lines(function) -> list:
    return sorted(n.lineno for n in ast.walk(function) if isinstance(n, ast.Call) and
                  _call_name(n.func) == "need_memory")


def _top_level_functions(tree):
    """(qualified name, node) for every module-level function and every method of a module-level class."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield node.name, node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    yield f"{node.name}.{item.name}", item


def sites_in(relative: str, text: str) -> dict:
    """{"file::function::what": guarded?} for every place in one source file. A place is guarded by
    batch=batch_for(...) on its own call, or by a need_memory( call on an earlier line of the same function."""
    tree = ast.parse(text, filename=relative)
    imported, sentences = _imported(tree), _sentences(tree)
    sites, seen = {}, set()
    for qualname, function in _top_level_functions(tree):
        checks, batch_names = _need_memory_lines(function), _batch_names(function)
        for node in ast.walk(function):
            seen.add(id(node))
            python = _what_python(node, imported)
            for what in ([python] if python else []) + _what_r(node, sentences):
                key = f"{relative}::{qualname}::{what}"
                ok = any(line < node.lineno for line in checks) or _guarded_by_batch(node, imported, batch_names)
                sites[key] = sites.get(key, True) and ok
    for node in ast.walk(tree):  # code at module level (outside any function) is never guarded
        if id(node) not in seen:
            python = _what_python(node, imported)
            for what in ([python] if python else []) + _what_r(node, sentences):
                sites[f"{relative}::<module>::{what}"] = False
    return sites


def find_sites() -> dict:
    """sites_in() for every source file of simplydata."""
    sites = {}
    for relative, path in _source_files():
        sites.update(sites_in(relative, path.read_text(encoding="utf-8")))
    return sites


SITES = find_sites()


EXAMPLE = '''
import numpy as np
from scipy import stats
from scipy.cluster.hierarchy import linkage as make_tree
from scipy.spatial.distance import pdist
from scipy.stats import bootstrap


def plain(x):
    d = x[:, None] - x[None, :]
    return pdist(x), make_tree(x), np.subtract.outer(x, x), stats.bootstrap((x,), np.mean), d


def by_name(x):
    return bootstrap((x,), np.mean), x[:, np.newaxis] - x[np.newaxis, :]


def ellipsis(x):
    return x[..., None] - x[None, ...]


def joined(a, b):
    code = "d <- stats::dist(x); s <- cluster::silhouette(k, d)"
    print("as R vegan::adonis2(d ~ g) (a sentence, not R code)")
    return a.join(b, how="cross"), code, r_call("vegan::vegdist(x)", what="Distances (R vegan::mantel())")


def batched(x):
    return stats.bootstrap((x,), np.mean, batch=batch_for(len(x))), stats.PermutationMethod(batch=batch_for(9))


def fixed_batch(x):
    return stats.bootstrap((x,), np.mean, batch=100), stats.power(test, rvs, n, batch=1000)


def guarded(x):
    need_memory("step", 8 * len(x) ** 2, "a distance for every pair", "Give fewer rows.")
    return pdist(x)


def checked_too_late(x):
    d = pdist(x)
    need_memory("step", 8 * len(x) ** 2, "a distance for every pair", "Give fewer rows.")
    return d, stats.goodness_of_fit(stats.norm, x)
'''


def test_the_scan_finds_each_kind_of_place():
    found = sites_in("example.py", EXAMPLE)
    unguarded = {"plain::x[:, None] - x[None, :]", "plain::pdist", "plain::linkage", "plain::outer", "plain::bootstrap",
                 "by_name::bootstrap", "by_name::x[:, None] - x[None, :]", "ellipsis::x[:, None] - x[None, :]",
                 'joined::how="cross"', "joined::stats::dist", "joined::silhouette", "joined::vegdist",
                 "fixed_batch::bootstrap", "fixed_batch::power", "checked_too_late::pdist"}
    guarded = {"batched::bootstrap", "batched::PermutationMethod", "guarded::pdist",
               "checked_too_late::goodness_of_fit"}
    assert found == {**{f"example.py::{k}": False for k in unguarded}, **{f"example.py::{k}": True for k in guarded}}


def test_the_scan_finds_the_resampling_places_guarded():
    # memory batch 1: SciPy's resampling gets batch= in every word that uses it
    for key in ("table/resampling.py::bootstrap_interval::bootstrap",
                "table/resampling.py::resample_p::permutation_test",
                "table/models_extra.py::bootstrap_effects::bootstrap",
                "table/stat_tests.py::StatTestWords._more_average_test::PermutationMethod",
                "table/stat_tests.py::StatTestWords._counts_engine::MonteCarloMethod",
                "table/more_tests.py::MoreTestWords._ad_many::PermutationMethod"):
        assert SITES.get(key) is True, key


def test_no_new_unguarded_all_pairs_place():
    new = sorted(key for key, ok in SITES.items() if not ok and key not in ALLOWLIST)
    assert not new, (
        "These calls grow with all pairs of rows (or rows x resamples) and have no memory guard:\n  "
        + "\n  ".join(new) + "\nCall _memory_guard.need_memory(step, bytes_needed, what, instead) before the "
        "allocation in that function (or pass batch=batch_for(n) to SciPy's resampling). Only if there is a real "
        "reason, add the place to ALLOWLIST in tests/test_no_unguarded_all_pairs.py with that reason.")


@pytest.mark.parametrize("key", sorted(ALLOWLIST))
def test_each_allowlisted_place_is_still_there_and_unguarded(key):
    assert key in SITES, f"{key} is gone: take it off ALLOWLIST"
    assert SITES[key] is False, f"{key} is guarded now: take it off ALLOWLIST (the list only shrinks)"
    assert ALLOWLIST[key].strip(), f"{key}: give the one-line reason"
