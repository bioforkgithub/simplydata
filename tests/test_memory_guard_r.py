"""Memory batch 3: the R words that work on all pairs of rows check R's memory before any R call.

R runs inside the Python process (rpy2), with no memory cap of its own, so these words call need_memory() with R's
own working memory (community_r.R_BYTES_PER_PAIR, measured) BEFORE R is asked anything:

(a) above the limit each word stops with a plain sentence that names the size and the way out, quickly, and R is
    never called (R is replaced by a stand-in that fails the test when it is reached; the limit of one word is set
    to 1 MB, so the tables stay small). The silhouette width is an extra figure: add_clusters leaves it out with a
    note and makes the same clusters. Moran's I suggests nearest=8 but never switches to it by itself.
(b) below the limit the answers are the same as before: the R code each word sends to R is exactly the code before
    memory batch 3, and add_principal_coordinates now runs cmdscale once and works out the goodness of fit from its
    eigenvalues, the same numbers as cmdscale(d, k = j)$GOF[2] (checked bit for bit against the old R code, in R).
(c) the estimate is honest: in a fresh process, at a moderate size, the memory the word takes stays below the
    estimate (with a margin for the memory allocator).

The refusal tests and the cmdscale-once test fail on the code before memory batch 3 (R was called, and cmdscale ran
k + 1 times). Tests that run R are skipped only where R is missing; CI (SIMPLYDATA_REQUIRE_R=1) runs them.
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
import time
import tracemalloc

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata import _memory_guard as guard
from simplydata import _r
from simplydata.table import community_r, places_r

GB = 10 ** 9
COUNTS = ["a", "b", "c", "d", "e", "f"]


class RCalled(Exception):
    """R was reached."""


@pytest.fixture(autouse=True)
def _fresh_limit():
    guard._set_word_limit(None)
    yield
    guard._set_word_limit(None)


@pytest.fixture
def small_limit(monkeypatch):
    """1 MB for one word, plenty of free memory, and R replaced by a stand-in that fails when it is called."""
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: 64 * GB)
    guard._set_word_limit(0.001)
    calls = []

    def r_call(code, *args, **kwargs):
        calls.append(code)
        raise RCalled(code[:60])

    monkeypatch.setattr(_r, "need_r", lambda *a, **k: None)
    monkeypatch.setattr(_r, "r_ready", lambda *a, **k: True)
    monkeypatch.setattr(_r, "r_call", r_call)
    return calls


def _counts(rows, seed=1):
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame(rng.poisson(5, size=(rows, len(COUNTS))) + 1, columns=COUNTS)
    frame["group"] = np.array(["x", "y", "z"])[np.arange(rows) % 3]
    frame["east"], frame["north"] = rng.uniform(0, 100, rows), rng.uniform(0, 100, rows)
    frame["temperature"], frame["salinity"] = rng.normal(10, 2, rows), rng.normal(30, 3, rows)
    frame["zinc"] = rng.normal(size=rows)
    return sdata.table(frame)


def _refused_quickly(calls, run, *texts):
    tracemalloc.start()
    start = time.perf_counter()
    with pytest.raises(SimplydataError) as error:
        run()
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    message = str(error.value)
    assert not calls, "R was called before the refusal"
    assert seconds < 2 and peak < 50 * 2 ** 20
    assert "of working memory for" in message and "stopped before starting" in message, message
    for text in texts:
        assert text in message, (text, message)
    return message


# ---------------------------------------------------------------- (a) refusals before any R call
def test_principal_coordinates_refuses_before_r(small_limit):
    table = _counts(200)  # 19,900 pairs x 128 bytes = 2.5 MB
    message = _refused_quickly(small_limit, lambda: table.add_principal_coordinates(columns=COUNTS),
                               "add_principal_coordinates() would need about", "19,900 pairs of the 200 rows",
                               "R stats::cmdscale", "table.keep_random_rows(")
    assert "with_seed=1)" in message


@pytest.mark.parametrize("test_method, words", [("permanova", "PERMANOVA and its spread check"),
                                                ("anosim", "ANOSIM and its spread check")])
def test_compare_profiles_refuses_before_r(small_limit, test_method, words):
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.compare_profiles_of(COUNTS, for_each_group_in="group",
                                                                     test_method=test_method),
                     "compare_profiles_of() would need about", words, "19,900 pairs of the 200 rows")


def test_simper_counts_the_pairs_between_groups_and_the_columns(small_limit):
    table = _counts(200)  # groups of 67, 67, 66: 13,333 pairs between groups x (256 + 6 x 48) bytes = 7.3 MB
    _refused_quickly(small_limit, lambda: table.compare_profiles_of(COUNTS, for_each_group_in="group",
                                                                     show="contributions"),
                     "SIMPER (R vegan::simper)", "each of the 6 columns", "13,333 pairs of rows from two different "
                     "groups", "for_each_group_in=", "fewer columns")


@pytest.mark.parametrize("test_method, words", [("mantel", "Mantel test"), ("procrustes", "Procrustes test")])
def test_correlation_between_profiles_refuses_before_r(small_limit, test_method, words):
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.find_correlation_between_profiles(
        first=COUNTS, second=["temperature", "salinity"], test_method=test_method),
        "find_correlation_between_profiles() would need about", words)


def test_nmds_refuses_before_r(small_limit):
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.add_nmds(columns=COUNTS), "add_nmds() would need about",
                     "R vegan::metaMDS", "19,900 pairs")


@pytest.mark.parametrize("measure", ["hellinger", "aitchison", "robust aitchison"])
def test_nmds_on_distances_only_r_gives_refuses_before_r(small_limit, measure):
    # review of memory batch 3: these distances come from R vegdist, which add_nmds asked for before its own
    # (bigger) check; 200 rows: vegdist's share fits 1 MB (0.5 MB), the NMDS does not (7.6 MB)
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.add_nmds(columns=COUNTS, measure=measure),
                     "add_nmds() would need about", "R vegan::metaMDS", "19,900 pairs")


def test_nmds_and_permanova_check_the_memory_before_asking_for_r(small_limit, monkeypatch):
    # review of memory batch 3: the size is checked before need_r (which loads R and its packages)
    def need_r(*args, **kwargs):
        small_limit.append("need_r")
        raise RCalled("need_r")

    monkeypatch.setattr(_r, "need_r", need_r)
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.add_nmds(columns=COUNTS), "add_nmds() would need about")
    _refused_quickly(small_limit, lambda: table.compare_profiles_of(COUNTS, for_each_group_in="group"),
                     "compare_profiles_of() would need about")


def test_db_rda_refuses_before_r(small_limit):
    # review of memory batch 3: only vegdist's share (24 bytes a pair) was checked; vegan::dbrda and its tests take
    # about 320 (200 rows: vegdist fits 1 MB, dbrda does not)
    table = _counts(200)
    _refused_quickly(small_limit, lambda: table.explain_profiles_of(columns=COUNTS, using=["temperature", "salinity"]),
                     "explain_profiles_of() would need about", "R vegan::dbrda", "19,900 pairs")


def test_automatic_clusters_refuse_before_r(small_limit):
    table = _counts(250)  # 31,125 pairs x 48 bytes = 1.5 MB: the silhouette widths choose the number
    _refused_quickly(small_limit, lambda: table.add_clusters(columns=COUNTS, how_many="automatic"),
                     "add_clusters() would need about", "the silhouette widths", "Give how_many= a number")
    _refused_quickly(small_limit, lambda: table.add_clusters(columns=COUNTS, how_many=3, show="silhouette"),
                     'Leave out show="silhouette"')


def test_silhouette_is_left_out_and_the_clusters_stay_the_same(small_limit, monkeypatch, capsys):
    table = _counts(250)

    def no_silhouette(*args, **kwargs):
        raise AssertionError("the silhouette was worked out")

    monkeypatch.setattr(community_r, "silhouettes", no_silhouette)
    big = table.add_clusters(columns=COUNTS, how_many=3, test_method="hierarchical")
    out = capsys.readouterr().out
    assert "Note: the average silhouette width is left out: R cluster::silhouette would need about" in out
    assert "31,125 pairs of the 250 rows" in out and "The clusters do not depend on it" in out
    assert "needs R (cluster package)" not in out
    monkeypatch.setattr(_r, "r_ready", lambda *a, **k: False)  # the clusters without any silhouette
    guard._set_word_limit(None)
    plain = table.add_clusters(columns=COUNTS, how_many=3, test_method="hierarchical")
    assert big._frame.to_pandas()["cluster"].tolist() == plain._frame.to_pandas()["cluster"].tolist()
    assert not small_limit


def test_moran_refuses_and_suggests_nearest_without_switching(small_limit):
    table = _counts(300)  # 44,850 pairs x 256 bytes = 11 MB
    message = _refused_quickly(small_limit, lambda: table.find_autocorrelation_of("zinc", x="east", y="north"),
                               "find_autocorrelation_of() would need about", "44,850 pairs of the 300 places",
                               "nearest=8", "Moran's I changes too")
    assert "keep_random_rows(" in message
    with pytest.raises(RCalled):  # nearest= needs little memory: no refusal, R is reached
        table.find_autocorrelation_of("zinc", x="east", y="north", nearest=8)
    assert "knearneigh(pts, k = 8)" in small_limit[-1]


def test_the_way_out_names_a_size_that_fits(monkeypatch):
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: 64 * GB)
    for per_pair in (48, 128, 256, 512):
        rows = community_r.rows_that_fit(per_pair)
        assert guard.pair_bytes(rows, bytes_per_pair=per_pair) <= guard.word_limit()
        assert guard.pair_bytes(int(rows * 1.02) + 2, bytes_per_pair=per_pair) > guard.word_limit() * 0.9
    assert community_r.rows_that_fit(48) == 9100  # 9,128 rows fit 2 GB at 48 bytes a pair, rounded down
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: 1 * GB)  # half of 1 GB free
    assert guard.pair_bytes(community_r.rows_that_fit(48), bytes_per_pair=48) <= GB / 2


# ---------------------------------------------------------------- (b) the same answers below the limit
@pytest.fixture
def r_code(monkeypatch):
    """The R code each word sends to R (R itself is not run)."""
    calls = []

    def r_call(code, *args, **kwargs):
        calls.append(code)
        raise RCalled(code[:60])

    monkeypatch.setattr(_r, "need_r", lambda *a, **k: None)
    monkeypatch.setattr(_r, "r_call", r_call)
    return calls


X = np.arange(1, 25, dtype=float).reshape(8, 3)
BRAY = 'd <- vegan::vegdist(x, method = "bray"); '
OLD_CODE = {  # the R code of each word before memory batch 3 (unchanged: only the memory check comes first)
    "anosim": ('set.seed(1); ' + BRAY + "g <- factor(g); a <- vegan::anosim(d, g, permutations = 99); "
               "b <- vegan::betadisper(d, g); t <- vegan::permutest(b, permutations = 99); "
               "list(r = a$statistic, p = a$signif, spread_f = t$tab$F[1], spread_p = t$tab[['Pr(>F)']][1], "
               "distances = as.numeric(b$distances))"),
    "simper": ("colnames(x) <- simplydata_columns; g <- factor(g); "
               "s <- summary(vegan::simper(x, g, permutations = 0)); "
               "lapply(s, function(t) list(column = rownames(t), average = t$average, sd = t$sd, ratio = t$ratio, "
               "ava = t$ava, avb = t$avb, cumsum = t$cumsum))"),
    "mantel": ('set.seed(1); ' + BRAY + "e <- stats::dist(scale(y)); "
               't <- vegan::mantel(d, e, method = "pearson", permutations = 99); list(r = t$statistic, p = t$signif)'),
    "procrustes": ('set.seed(1); ' + BRAY + "e <- stats::dist(scale(y)); "
                   "t <- vegan::protest(stats::cmdscale(d, k = 2), stats::cmdscale(e, k = 2), permutations = 99); "
                   "list(r = t$t0, p = t$signif, ss = t$ss)"),
    "silhouette": ('d <- stats::dist(x); s <- cluster::silhouette(as.integer(k), d); '
                   'list(width = s[, "sil_width"], neighbour = s[, "neighbor"], average = summary(s)$avg.width)'),
    "permanova": ('set.seed(1); ' + BRAY + "g <- factor(g); a <- vegan::adonis2(d ~ g, permutations = 99); "
                  "b <- vegan::betadisper(d, g); t <- vegan::permutest(b, permutations = 99); "
                  "list(f = a$F[1], r2 = a$R2[1], p = a[['Pr(>F)']][1], spread_f = t$tab$F[1], "
                  "spread_p = t$tab[['Pr(>F)']][1], distances = as.numeric(b$distances))"),
    "nmds": ('set.seed(1); ' + BRAY + "fit <- vegan::metaMDS(d, k = 2, try = 20, trymax = 100, "
             "autotransform = FALSE, trace = 0); list(points = unclass(fit$points), stress = fit$stress, "
             "converged = isTRUE(as.numeric(fit$converged) > 0))"),
    "moran": ('pts <- sf::st_as_sf(data.frame(x = x, y = y), coords = c("x", "y")); '
              'nb <- spdep::dnearneigh(pts, 0, Inf); '
              'lw <- spdep::nb2listwdist(nb, pts, type = "idw", alpha = 1, style = "W"); '
              "set.seed(1); m <- spdep::moran.mc(z, lw, nsim = 999); t <- spdep::moran.test(z, lw); "
              'l <- spdep::moran.test(z, lw, alternative = "less"); '
              'list(i = m$statistic, p = m$p.value, expected = t$estimate[["Expectation"]], p_less = l$p.value)'),
}


def test_the_r_code_is_the_same_as_before(r_code):
    from simplydata.table.patterns import _r_nmds, _r_permanova

    groups = np.array(["x", "y"] * 4, dtype=object)
    runs = {
        "anosim": lambda: community_r.anosim(X, "bray-curtis", groups, 99, 1),
        "simper": lambda: community_r.simper(X, groups, ["a", "b", "c"]),
        "mantel": lambda: community_r.profile_correlation(X, X, "bray-curtis", "scaled euclidean", "mantel", 99, 1),
        "procrustes": lambda: community_r.profile_correlation(X, X, "bray-curtis", "scaled euclidean", "procrustes",
                                                              99, 1),
        "silhouette": lambda: community_r.silhouettes([1, 1, 1, 1, 2, 2, 2, 2], X, None),
        "permanova": lambda: _r_permanova(X, "bray-curtis", groups, 99, 1),
        "nmds": lambda: _r_nmds(X, "bray-curtis", 2, 20, 1),
        "moran": lambda: places_r.moran(X[:, 0], X[:, 1], X[:, 2]),
    }
    for name, run in runs.items():
        with pytest.raises(RCalled):
            run()
        assert r_code[-1] == OLD_CODE[name], name


def test_principal_coordinates_runs_cmdscale_once(r_code):
    with pytest.raises(RCalled):
        community_r.principal_coordinates(X, "bray-curtis", 3)
    code = r_code[-1]
    assert code.count("cmdscale(") == 2, code  # cmdscale once and vegan::wcmdscale once (before: k + 2 calls)
    assert code.count("stats::cmdscale(") == 1 and "GOF" not in code


OLD_PCOA = ('d <- vegan::vegdist(x, {measure}); p <- stats::cmdscale(d, k = {k}, eig = TRUE); '
            "list(points = unname(p$points), eig = p$eig, "
            "gof = sapply(seq_len({k}), function(j) stats::cmdscale(d, k = j, eig = TRUE)$GOF[2]), "
            "vegan_first = summary(vegan::eigenvals(vegan::wcmdscale(d, eig = TRUE)))[2, 1])")


@pytest.mark.parametrize("measure", ["bray-curtis", "jaccard", "euclidean", "hellinger"])
def test_principal_coordinates_same_numbers_as_cmdscale_k_plus_one_times(needs_r, measure):
    rng = np.random.default_rng(7)
    for rows in (9, 23, 60):
        x = rng.poisson(3, size=(rows, 6)).astype(float) + (np.arange(6) == 0)
        for k in (1, 2, 4):
            new = community_r.principal_coordinates(x, measure, k)
            old = _r.r_call(OLD_PCOA.format(measure=community_r.VEGDIST[measure], k=k), packages=("vegan",), x=x)
            assert np.array_equal(np.atleast_1d(np.asarray(old["gof"], dtype=float)), new["gof"]), (rows, k)
            assert np.array_equal(np.asarray(old["eig"], dtype=float), new["eig"])
            assert float(old["vegan_first"][0]) == new["vegan_first"]
            assert np.array_equal(np.asarray(old["points"], dtype=float).reshape(new["points"].shape, order="F")
                                  if np.ndim(old["points"]) == 1 else np.asarray(old["points"], dtype=float),
                                  new["points"])


# ---------------------------------------------------------------- (c) the estimate holds in a fresh process
PEAK_CODE = """
import json, sys
import numpy as np, pandas as pd
import simplydata as sdata

def peak():
    if sys.platform == "win32":  # the process's peak private memory (commit), which R's own memory is part of
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (n, ctypes.c_size_t) for n in ("peak_set", "now_set", "a", "b", "c", "d", "commit", "peak_commit")]
        kernel, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        c = Counters(); c.cb = ctypes.sizeof(c)
        if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(c), c.cb):
            raise OSError("GetProcessMemoryInfo failed")
        return c.peak_commit
    if sys.platform.startswith("linux"):  # the peak resident set since the last reset (VmHWM)
        for line in open("/proc/self/status"):
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
        raise OSError("no VmHWM in /proc/self/status")
    # macOS: the peak of the process's physical footprint (proc_pid_rusage, rusage_info_v4), the figure macOS itself
    # counts as a process's memory. The peak resident set (ru_maxrss) leaves out the pages macOS compresses or swaps
    # out when the runner is short of memory (macOS runners have 7 GB for two test workers), so it can read less
    # than the word took. The footprint keeps those pages.
    import ctypes, os
    names = ("user_time system_time pkg_idle_wkups interrupt_wkups pageins wired_size resident_size phys_footprint "
             "proc_start_abstime proc_exit_abstime child_user_time child_system_time child_pkg_idle_wkups "
             "child_interrupt_wkups child_pageins child_elapsed_abstime diskio_bytesread diskio_byteswritten "
             "cpu_time_qos_default cpu_time_qos_maintenance cpu_time_qos_background cpu_time_qos_utility "
             "cpu_time_qos_legacy cpu_time_qos_user_initiated cpu_time_qos_user_interactive billed_system_time "
             "serviced_system_time logical_writes lifetime_max_phys_footprint instructions cycles billed_energy "
             "serviced_energy interval_max_phys_footprint runnable_time").split()
    class Info(ctypes.Structure):
        _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(n, ctypes.c_uint64) for n in names]
    info = Info()
    if ctypes.CDLL("/usr/lib/libSystem.B.dylib").proc_pid_rusage(os.getpid(), 4, ctypes.byref(info)) != 0:
        raise OSError("proc_pid_rusage failed")
    if not 0 < info.phys_footprint <= info.lifetime_max_phys_footprint < 2 ** 40:  # the fields were read right
        raise OSError("unexpected rusage_info_v4: %d, %d" % (info.phys_footprint, info.lifetime_max_phys_footprint))
    return info.lifetime_max_phys_footprint

def reset_peak():
    # Linux keeps the peak from R's start-up, which is above a word's own work: write 5 to clear_refs to start the
    # peak again from now (Windows and macOS have no reset; there the warm-up run is already above the start-up)
    if sys.platform.startswith("linux"):
        with open("/proc/self/clear_refs", "w") as handle:
            handle.write("5")

def table(rows):
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(rng.poisson(5, size=(rows, 6)) + 1, columns=list("abcdef"))
    frame["group"] = np.array(["x", "y", "z"])[np.arange(rows) % 3]
    return sdata.table(frame)

def run(rows):
    t = table(rows)
    {call}

run(30)  # R and its packages loaded first
reset_peak()
before = peak()
run({rows})
print(json.dumps({{"before": before, "grew": peak() - before}}))
"""


FRESH_PROCESS = 5 * 10 ** 8  # room for the fresh process itself (Python, R and vegan) before the word asks
WAIT_FOR_FREE_MEMORY = 900  # seconds; other tests run on the other workers at the same time and finish
TOO_LITTLE_FREE = "more than half of the memory this computer has free now"


def _grew(call, rows, per):
    """The growth of the peak memory of a fresh process while the word runs once on `rows` rows.

    The word's own guard refuses when its estimate is above half of the free memory, and then nothing is measured.
    So the free memory the guard needs (twice the estimate, and room for the process) is a precondition of the
    measurement: wait while other tests hold the memory, and run again when the guard refused for want of free
    memory only. When the runner never has that memory, the test fails and says so; any other refusal or error
    fails at once."""
    code = textwrap.dedent(PEAK_CODE).format(call=call, rows=rows)
    needed = 2 * guard.pair_bytes(rows, bytes_per_pair=per) + FRESH_PROCESS
    deadline = time.monotonic() + WAIT_FOR_FREE_MEMORY
    while True:
        free = guard._ask_free_memory()  # None where the computer cannot be asked (macOS): the guard does not ask
        if free is None or free >= needed:
            done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=1800,
                                  env={**__import__("os").environ, "MPLBACKEND": "Agg",
                                       "SIMPLYDATA_NO_CITE_LIST": "1"})
            if done.returncode == 0 or TOO_LITTLE_FREE not in done.stderr or time.monotonic() > deadline:
                break
        elif time.monotonic() > deadline:
            pytest.fail(f"the runner never had the {needed / GB:.2f} GB free that a measurement at {rows:,} rows "
                        f"needs in {WAIT_FOR_FREE_MEMORY} s ({free / GB:.2f} GB free), so nothing was measured")
        time.sleep(10)
    assert done.returncode == 0, done.stderr[-2000:]
    found = json.loads(done.stdout.strip().splitlines()[-1])
    assert found["before"] > 0, found  # the peak could be read (it reads 0 when the call fails)
    return found["grew"]


# review of memory batch 3: two sizes, so the fixed overhead of the allocator cancels, and the growth per pair of
# rows between them must stay below the estimate; at the larger size the estimate is several times the margin
@pytest.mark.parametrize("call, rows, per_pair", [
    # the big sizes keep each estimate (0.65 and 0.77 GB) under the guard's limit on a CI runner with 1.7 GB free
    # (3,000 and 2,500 rows went over it, so the guard stopped the word before anything was measured)
    ('t.add_principal_coordinates(columns=list("abcdef"))', (1500, 2600), "principal coordinates"),
    ('t.compare_profiles_of(list("abcdef"), for_each_group_in="group", permutations=99)', (1200, 2000),
     "permanova"),
    ('t.add_clusters(columns=list("abcdef"), how_many=3, test_method="hierarchical", show="silhouette")',
     (2500, 5000), "silhouette"),
])
@pytest.mark.xdist_group("r-memory-peak")  # one measurement at a time, so the three do not take each other's memory
def test_the_memory_a_word_takes_stays_below_its_estimate(needs_r, call, rows, per_pair):
    small, big = rows
    per = community_r.R_BYTES_PER_PAIR[per_pair]
    grew_small, grew_big = _grew(call, small, per), _grew(call, big, per)
    estimate = guard.pair_bytes(big, bytes_per_pair=per)
    assert estimate > 3 * 150 * 10 ** 6, estimate  # the margin below is small next to the estimate
    assert grew_big < estimate + 150 * 10 ** 6, (grew_big, estimate)  # 150 MB for the allocator and Python's copies
    growth = (grew_big - grew_small) / (guard.pairs(big) - guard.pairs(small))
    assert 0 < growth < per, (growth, per, grew_small, grew_big)
