"""Guard: no new calculation that grows with all pairs of rows (or rows x resamples) without the memory guard.

A distance for every pair of rows, a cross join, an outer product or a bootstrap with all its resamples at once can
fill the computer's memory on a big table. simplydata's memory guard (src/simplydata/_memory_guard.py) stops such a
word with a plain sentence before it starts (need_memory), or hands SciPy the resamples in batches (batch=).

This test reads the source (ast, nothing is run) and finds every call that can grow that way:

* Python: pdist, cdist, squareform, linkage, cophenet, optimal_leaf_ordering, np.outer / <ufunc>.outer, np.kron,
  x[:, None] - x[None, :], how="cross", stats.bootstrap, permutation_test, monte_carlo_test, PermutationMethod,
  MonteCarloMethod, BootstrapMethod, theilslopes, RBFInterpolator, wasserstein_distance_nd, multiscale_graphcorr,
  geometric_discrepancy;
* R code run through rpy2 (a string with an R assignment "<-"): stats::dist, vegdist, cmdscale, metaMDS, adonis2,
  betadisper, anosim, simper, mantel, protest, dnearneigh, silhouette.

Each one is guarded when its own call has batch= (the resampling calls) or its function calls need_memory( (the
enclosing top-level function or method). Every place not guarded yet is in ALLOWLIST with a one-line reason.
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
    "wasserstein_distance_nd", "multiscale_graphcorr", "geometric_discrepancy",
}
# The calls that take batch= themselves (SciPy's resampling): batch= on the call guards them
BATCH_NAMES = {"bootstrap", "permutation_test", "monte_carlo_test", "PermutationMethod", "MonteCarloMethod",
               "BootstrapMethod"}
R_PATTERNS = {
    "stats::dist": r"(?<![\w.:])(?:stats::)?dist\s*\(", "vegdist": r"\bvegdist\s*\(", "cmdscale": r"\bw?cmdscale\s*\(",
    "metaMDS": r"\bmetaMDS\s*\(", "adonis2": r"\badonis2\s*\(", "betadisper": r"\bbetadisper\s*\(",
    "anosim": r"\banosim\s*\(", "simper": r"\bsimper\s*\(", "mantel": r"\bmantel\s*\(", "protest": r"\bprotest\s*\(",
    "dnearneigh": r"\bdnearneigh\s*\(", "silhouette": r"\bsilhouette\s*\(",
}

# Places not guarded yet: "file::function::what" -> why. It may only shrink (memory batches 2 and 3 take most off).
ALLOWLIST = {
    '_trend_season.py::lag1_after_sen_line::theilslopes':
        'guarded in memory batch 2: Theil-Sen keeps every pair of times (~22 n^2 bytes), item 10',
    '_trend_season.py::sen_slope::theilslopes':
        'guarded in memory batch 2: Theil-Sen keeps every pair of times (~22 n^2 bytes), item 10',
    'numbers/more_number_words.py::MoreNumberWords.make_pair_table_with::kron':
        'the size is the product of the two lists the user gives on purpose; the general size check is memory batch 5 '
        '(item 18)',
    'numbers/more_number_words.py::MoreNumberWords.make_pair_table_with::outer':
        'the size is the product of the two lists the user gives on purpose; the general size check is memory batch 5 '
        '(item 18)',
    'table/between.py::join_many_directions::RBFInterpolator':
        'guarded in memory batch 2: the smooth surface solves a dense (n + 3)^2 system; limit ~5k points (item 11)',
    'table/community_r.py::anosim::anosim':
        'guarded in memory batch 3: R vegan::anosim on all pairs of rows; pairs limit with a sentence (item 8)',
    'table/community_r.py::anosim::betadisper':
        'guarded in memory batch 3: R vegan::betadisper on all pairs of rows; pairs limit with a sentence (item 8)',
    'table/community_r.py::distance_code::vegdist':
        'guarded in memory batch 3: builds the R distance code; each R word that runs it gets the pairs limit (item '
        '8)',
    'table/community_r.py::principal_coordinates::cmdscale':
        'guarded in memory batch 3: R cmdscale 2 + k times on all pairs; cmdscale once and a pairs limit (item 8)',
    'table/community_r.py::profile_correlation::cmdscale':
        "guarded in memory batch 3: R vegan::protest's cmdscale on all pairs of rows; pairs limit (item 8)",
    'table/community_r.py::profile_correlation::mantel':
        'guarded in memory batch 3: R vegan::mantel on two all-pairs distance sets; pairs limit (item 8)',
    'table/community_r.py::profile_correlation::protest':
        'guarded in memory batch 3: R vegan::protest on all pairs of rows; pairs limit (item 8)',
    'table/community_r.py::profile_correlation::stats::dist':
        'guarded in memory batch 3: R stats::dist on all pairs of rows; pairs limit (item 8)',
    'table/community_r.py::silhouettes::silhouette':
        'guarded in memory batch 3: R cluster::silhouette on all pairs; skipped with a sentence above the pairs limit '
        '(item 2)',
    'table/community_r.py::silhouettes::stats::dist':
        'guarded in memory batch 3: R stats::dist for the silhouette; skipped above the pairs limit (item 2)',
    'table/community_r.py::simper::simper':
        'guarded in memory batch 3: R vegan::simper over the pairs of rows of each pair of groups; pairs limit (item '
        '8)',
    'table/distribution_words.py::DistributionTableWords._distances_between_groups::wasserstein_distance_nd':
        'guarded in memory batch 2: the n-dimensional Wasserstein distance builds an n x m cost matrix; plain limit '
        '(item 12)',
    'table/lines_more.py::LinesMoreWords._theil_sen::theilslopes':
        'guarded in memory batch 2: fit_line theil-sen keeps every pair of rows (~22 n^2 bytes); limit ~10k rows '
        '(item 10)',
    'table/more_table_words_2.py::MoreTableWords2.add_missing_combinations_of::how="cross"':
        'guarded in memory batch 2: multiply the unique counts first and refuse above a limit (item 6)',
    'table/more_table_words_3.py::MoreTableWordsThree._join_every_combination::how="cross"':
        'guarded in memory batch 2: the cross join gets a byte limit with a sentence (item 5)',
    'table/more_table_words_3.py::MoreTableWordsThree._join_where::how="cross"':
        'guarded in memory batch 2: where= counts pairs today; it becomes pairs x columns x 8 bytes (item 5)',
    'table/nearest_words.py::NearestWords.find_distances_to_rows_of::cdist':
        'guarded in memory batch 2: rows x rows distances; a cell limit with a sentence (item 4)',
    'table/nearest_words.py::NearestWords.find_nearest_rows_to::cdist':
        'guarded in memory batch 2: rows x rows distances; a cell limit with a sentence (item 4)',
    'table/patterns.py::PatternWords.add_clusters::linkage':
        'guarded in memory batch 2: hierarchical clusters keep all pairs (8 n^2 bytes); refuse above the pairs limit '
        '(item 2)',
    'table/patterns.py::PatternWords.find_distances_between_rows::cdist':
        'guarded in memory batch 2: the full distance table; a frame straight from NumPy and a cell limit (item 4)',
    'table/patterns.py::_distances::pdist':
        'guarded in memory batch 2: the condensed distances of all pairs; its callers get the pairs limit (items 2, '
        '4)',
    'table/patterns.py::_r_nmds::metaMDS':
        'guarded in memory batch 3: R vegan::metaMDS on all pairs of rows; pairs limit (item 8)',
    'table/patterns.py::_r_permanova::adonis2':
        'guarded in memory batch 3: R vegan::adonis2 on all pairs of rows; pairs limit (item 8)',
    'table/patterns.py::_r_permanova::betadisper':
        'guarded in memory batch 3: R vegan::betadisper on all pairs of rows; pairs limit (item 8)',
    'table/patterns.py::_square::squareform':
        'guarded in memory batch 2: the square distance table; a cell limit with a sentence (item 4)',
    'table/places_r.py::moran_code::dnearneigh':
        "guarded in memory batch 3: R spdep all-pairs neighbours for Moran's I; a sentence that suggests nearest=8 "
        '(item 8)',
    'table/summaries.py::SummaryWords._link_measure::multiscale_graphcorr':
        'guarded in memory batch 2: multiscale graph correlation keeps n x n distance tables; plain limit (item 12)',
    'table/time_series.py::TimeSeriesWords.find_trend_of::theilslopes':
        'guarded in memory batch 2: Theil-Sen keeps every pair of times (~22 n^2 bytes), item 10',
    'words/charts.py::_cluster_order::linkage':
        'guarded in memory batch 2: draw_heatmap(cluster=True) shares the pairs limit (item 13)',
    'words/community_charts.py::CommunityChartWords.draw_cluster_tree::cophenet':
        'guarded in memory batch 2: draw_cluster_tree shares the pairs limit (item 13)',
    'words/community_charts.py::CommunityChartWords.draw_cluster_tree::linkage':
        'guarded in memory batch 2: draw_cluster_tree shares the pairs limit (item 13)',
    'words/community_charts.py::CommunityChartWords.draw_cluster_tree::pdist':
        'guarded in memory batch 2: draw_cluster_tree shares the pairs limit (item 13)',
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


def _has_none_index(node) -> bool:
    """x[:, None] or x[None, :]: a subscript that adds an axis."""
    if not isinstance(node, ast.Subscript):
        return False
    index = node.slice
    items = index.elts if isinstance(index, ast.Tuple) else [index]
    return any(isinstance(item, ast.Constant) and item.value is None for item in items)


def _string_text(node) -> str:
    """The literal text of a string or f-string (the {...} parts left out)."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str))
    return ""


def _aliases(tree) -> dict:
    """{local name: name} for `from scipy... import linkage as make_tree` (a listed name brought in under another)."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name in PYTHON_NAMES | {"bootstrap"} and alias.asname:
                    out[alias.asname] = alias.name
    return out


def _what_python(node, aliases) -> str | None:
    """What all-pairs (or rows x resamples) call this node is, or None."""
    if isinstance(node, ast.Call):
        name = _call_name(node.func)
        name = aliases.get(name, name) if isinstance(node.func, ast.Name) else name
        if name in PYTHON_NAMES:
            return name
        if name == "bootstrap" and (isinstance(node.func, ast.Attribute) or _call_name(node.func) in aliases):
            return "bootstrap"  # stats.bootstrap(...), or bootstrap imported under another name
        if name == "outer":  # np.outer, np.subtract.outer, or a NumPy ufunc held in a name (func.outer)
            return "outer"
        if any(k.arg == "how" and isinstance(k.value, ast.Constant) and k.value.value == "cross"
               for k in node.keywords):
            return 'how="cross"'
    if isinstance(node, ast.BinOp) and _has_none_index(node.left) and _has_none_index(node.right):
        return "x[:, None] - x[None, :]"
    return None


def _what_r(node) -> list:
    text = _string_text(node)
    if "<-" not in text:  # R code that simplydata runs has an assignment; sentences and help text do not
        return []
    return [name for name, pattern in R_PATTERNS.items() if re.search(pattern, text)]


def _guarded_by_batch(node, aliases) -> bool:
    if not isinstance(node, ast.Call):
        return False
    name = _call_name(node.func)
    return aliases.get(name, name) in BATCH_NAMES and any(k.arg == "batch" for k in node.keywords)


def _calls_need_memory(function) -> bool:
    return any(isinstance(n, ast.Call) and _call_name(n.func) == "need_memory" for n in ast.walk(function))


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
    """{"file::function::what": guarded?} for every place in one source file."""
    tree = ast.parse(text, filename=relative)
    aliases = _aliases(tree)
    sites, seen = {}, set()
    for qualname, function in _top_level_functions(tree):
        guarded_function = _calls_need_memory(function)
        for node in ast.walk(function):
            seen.add(id(node))
            python = _what_python(node, aliases)
            for what in ([python] if python else []) + _what_r(node):
                key = f"{relative}::{qualname}::{what}"
                sites[key] = sites.get(key, True) and (guarded_function or _guarded_by_batch(node, aliases))
    for node in ast.walk(tree):  # code at module level (outside any function) is never guarded
        if id(node) not in seen:
            python = _what_python(node, aliases)
            for what in ([python] if python else []) + _what_r(node):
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


def plain(x):
    d = x[:, None] - x[None, :]
    return pdist(x), make_tree(x), np.subtract.outer(x, x), stats.bootstrap((x,), np.mean), d


def joined(a, b):
    code = "d <- stats::dist(x); s <- cluster::silhouette(k, d)"
    return a.join(b, how="cross"), code, "as R vegan::adonis2() (a sentence, not R code)"


def batched(x):
    return stats.bootstrap((x,), np.mean, batch=100), stats.PermutationMethod(n_resamples=99, batch=10)


def guarded(x):
    need_memory("step", 8 * len(x) ** 2, "a distance for every pair", "Give fewer rows.")
    return pdist(x)
'''


def test_the_scan_finds_each_kind_of_place():
    found = sites_in("example.py", EXAMPLE)
    unguarded = {"plain::x[:, None] - x[None, :]", "plain::pdist", "plain::linkage", "plain::outer", "plain::bootstrap",
                 'joined::how="cross"', "joined::stats::dist", "joined::silhouette"}
    guarded = {"batched::bootstrap", "batched::PermutationMethod", "guarded::pdist"}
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
