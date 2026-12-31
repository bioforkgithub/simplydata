"""The memory guard: a word that would need a lot of working memory stops with a plain sentence before it starts.

Some calculations grow with the square of the rows (a distance for every pair of rows) or with rows x resamples
(the bootstrap, shuffling). On a big table they can fill the computer's memory and freeze it. The guard has two
parts, and the parent library still does all the maths:

* batch_for(n): for SciPy's resampling (bootstrap, permutation_test, PermutationMethod, MonteCarloMethod), how many
  resamples to hand SciPy at a time, so a batch holds a few hundred MB at most. SciPy's batch= draws the same random
  values in the same order whatever the batch; only the memory changes. batch_for_tables() is the same for the
  random tables of Fisher's test, where every batch must also hold more cells than the table's total count.
* need_memory(step, bytes_needed, what, instead): called BEFORE a big allocation with an estimate of its size. It
  refuses with a SimplydataError when the estimate is above the limit for one word (2 GB of working memory unless
  sdata.use_memory_up_to() raised it), or above half of the memory that is free now (so the computer keeps memory for
  everything else). Whether a big job starts can so differ between computers; its answer cannot. The
  sentence names the size in GB, what was to be made (rows, pairs) and the way out.

pairs(n, m) and pair_bytes(n, m, bytes_per_pair, copies) turn rows into the estimate that need_memory takes.
GB here is 1,000,000,000 bytes (as on a computer's specification sheet).

This file imports nothing from simplydata at the top: the SymPy helper process (_sympy_worker.py) loads it on its
own to read the free memory. Nothing is written, logged or sent anywhere: the guard only reads how much memory
the computer (or, on Linux, the container it runs in) has free.
"""

from __future__ import annotations

import math
import numbers
import os
import sys

GIGABYTE = 10 ** 9  # GB as on a specification sheet
MEGABYTE = 10 ** 6

WORD_LIMIT = 2 * GIGABYTE  # the working-memory limit of one word (half of the free memory when that is less)
BATCH_BUDGET = 256 * MEGABYTE  # the memory one batch of resamples may hold
BYTES_PER_RESAMPLED_VALUE = 24  # measured: SciPy holds about 24 bytes per value drawn (index, value, a copy)
UNKNOWN_FREE_MEMORY = 2 * 1024 ** 3  # what the SymPy helper assumes when the computer cannot be asked (2 GiB)
SMALLEST_LIMIT = MEGABYTE  # use_memory_up_to() takes at least 1 MB

_word_limit = [WORD_LIMIT]  # the limit in force (changed for the session by sdata.use_memory_up_to)


def _container_room(root: str = "/sys/fs/cgroup") -> int | None:
    """On Linux in a container (cgroup v2 or v1): the memory the container may still take, else None."""
    pairs_of_files = (("memory.max", "memory.current"),
                      ("memory/memory.limit_in_bytes", "memory/memory.usage_in_bytes"))
    for limit_name, used_name in pairs_of_files:
        limit_file, used_file = os.path.join(root, limit_name), os.path.join(root, used_name)
        try:
            with open(limit_file, encoding="ascii") as handle:
                limit = handle.read().strip()
            with open(used_file, encoding="ascii") as handle:
                used = int(handle.read().strip())
        except (OSError, ValueError):
            continue
        if limit == "max" or not limit.isdigit() or int(limit) >= 2 ** 60:  # no limit set
            return None
        return max(0, int(limit) - used)
    return None


def _ask_free_memory() -> int | None:
    """The memory this computer has free now, in bytes (Windows: available physical memory; Linux: MemAvailable,
    and no more than a container's own limit leaves; elsewhere the available pages), or None when the computer
    cannot be asked (macOS)."""
    try:
        if sys.platform == "win32":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                            ("available", ctypes.c_ulonglong), ("total_page", ctypes.c_ulonglong),
                            ("available_page", ctypes.c_ulonglong), ("total_virtual", ctypes.c_ulonglong),
                            ("available_virtual", ctypes.c_ulonglong), ("extended", ctypes.c_ulonglong)]

            status = Status()
            status.length = ctypes.sizeof(Status)
            if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                raise OSError("GlobalMemoryStatusEx")
            return int(status.available)
        free = None
        if os.path.exists("/proc/meminfo"):
            with open("/proc/meminfo", encoding="ascii") as info:
                for line in info:
                    if line.startswith("MemAvailable:"):
                        free = int(line.split()[1]) * 1024
                        break
        if free is None:
            free = int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES"))
        room = _container_room() if sys.platform.startswith("linux") else None
        return free if room is None else min(free, room)
    except (AttributeError, OSError, ValueError):  # pragma: no cover - no way to ask (macOS has no such page count)
        return None


def _memory_free_now() -> int:
    """The memory this computer has free now; 2 GiB when it cannot be asked (the SymPy helper then takes its
    smallest limit, 1 GiB)."""
    free = _ask_free_memory()
    return UNKNOWN_FREE_MEMORY if free is None else free


def _set_word_limit(gigabytes=None) -> None:
    """Change the working-memory limit of one word for this Python session; None puts back 2 GB (behind
    sdata.use_memory_up_to)."""
    if gigabytes is None:
        _word_limit[0] = WORD_LIMIT
        return
    good = isinstance(gigabytes, numbers.Real) and not isinstance(gigabytes, bool) and math.isfinite(gigabytes) \
        and gigabytes * GIGABYTE >= SMALLEST_LIMIT
    if not good:
        from ._errors import SimplydataError

        raise SimplydataError("gigabytes= needs a number of at least 0.001 (1 MB), such as gigabytes=8 (the working "
                              "memory one word may use; 2 is the usual limit).\nFor example:  "
                              "sdata.use_memory_up_to(gigabytes=8)")
    _word_limit[0] = int(float(gigabytes) * GIGABYTE)


def word_limit() -> int:
    """The working-memory limit of one word now, in bytes (2 GB unless changed for the session)."""
    return _word_limit[0]


def pairs(n: int, m: int | None = None) -> int:
    """The number of pairs: every pair of n rows once (n (n - 1) / 2), or every row of n with every row of m."""
    n = int(n)
    return n * (n - 1) // 2 if m is None else n * int(m)


def pair_bytes(n: int, m: int | None = None, bytes_per_pair: int = 8, copies: int = 1) -> int:
    """The bytes for one number per pair (8 bytes each by default), times the copies made at the same time."""
    return pairs(n, m) * int(bytes_per_pair) * int(copies)


KEEP_FEWER = "keep fewer rows first, such as table.keep_random_rows({rows}, with_seed=1)"


def _room() -> float:
    """The memory one word may use now: the limit, and half of the free memory when the computer can be asked."""
    room = word_limit()
    free = _ask_free_memory()
    return room if free is None else min(room, free / 2)


def rows_that_fit(bytes_per_pair: float, per: str = "pair") -> int:
    """The most rows that fit the memory one word may use now (the limit, and half of the free memory when the
    computer can be asked), rounded down to two significant figures. per="pair": bytes_per_pair bytes for each pair
    of rows (n (n - 1) / 2 pairs); per="cell": for each cell of a rows x rows table (n x n); per="row": for each row."""
    room = _room()
    per_unit = float(bytes_per_pair)
    if per == "row":
        rows = int(room // per_unit)
    elif per == "cell":
        rows = int(math.sqrt(room / per_unit))
        while rows > 2 and rows * rows * per_unit > room:
            rows -= 1
    else:
        rows = int((1 + math.sqrt(1 + 8 * room / per_unit)) / 2)
        while rows > 2 and pair_bytes(rows, bytes_per_pair=1) * per_unit > room:
            rows -= 1
    if rows >= 100:
        step = 10 ** (len(str(rows)) - 2)
        rows = rows // step * step
    return max(rows, 2)


def keep_fewer(bytes_per_pair: float, per: str = "pair") -> str:
    """The way out of a refusal: the table.keep_random_rows(...) call with a number of rows that fits."""
    return KEEP_FEWER.format(rows=f"{rows_that_fit(bytes_per_pair, per)}")


def batch_for(n: int, bytes_per_item: int = BYTES_PER_RESAMPLED_VALUE, budget: int | None = None) -> int:
    """How many resamples of n values to hand SciPy at a time (its batch=), so that one batch holds about budget
    bytes (256 MB): at least 1. SciPy draws the same values whatever the batch; only the memory changes."""
    budget = BATCH_BUDGET if budget is None else int(budget)
    return max(1, budget // max(1, int(n) * int(bytes_per_item)))


def batch_for_tables(n_resamples: int, cells: int, total: int, budget: int | None = None) -> int:
    """batch= for the random tables of SciPy fisher_exact (MonteCarloMethod on an r x c table with `cells` cells and
    `total` counts). SciPy tells one table from a batch of tables by their size, so every batch, the last one too,
    must hold more cells than the total count: all n_resamples at once when they fit the budget, else the largest
    batch that divides n_resamples exactly (all batches the same size) and holds more cells than the total.
    When no batch does both, all at once (as SciPy without batch=)."""
    n_resamples, cells, total = int(n_resamples), max(1, int(cells)), int(total)
    budget = BATCH_BUDGET if budget is None else int(budget)
    most = budget // (cells * BYTES_PER_RESAMPLED_VALUE)
    if n_resamples <= most:
        return n_resamples
    for batch in range(min(most, n_resamples), 0, -1):
        if batch * cells <= total:
            break
        if n_resamples % batch == 0:
            return batch
    return n_resamples


def _gigabytes(size: float, decimals: int = 1) -> str:
    """A size in bytes as plain GB text: "3.2 GB", "0.4 GB", "less than 0.1 GB"."""
    value = size / GIGABYTE
    if value < 10 ** -decimals:
        return f"less than {10 ** -decimals:g} GB"
    return f"{value:,.0f} GB" if value >= 100 else f"{value:,.{decimals}f} GB"


def _two_sizes(needed: float, other: float) -> tuple:
    """The two sizes as text, with enough decimals that the larger one never reads the same as the smaller."""
    for decimals in (1, 2, 3):
        a, b = _gigabytes(needed, decimals), _gigabytes(other, decimals)
        if a != b:
            return a, b
    return f"slightly more than {_gigabytes(other, 3)}", _gigabytes(other, 3)


def need_memory(step: str, bytes_needed: float, what: str, instead: str) -> None:
    """Stop before a big allocation that would need more working memory than one word may use (2 GB unless
    sdata.use_memory_up_to() changed it) or more than half of the memory free now. step names the word
    ("add_clusters"), what says what was to be made, with the rows or pairs ("a distance for each of the 450 million
    pairs of the 30,000 rows"), and instead gives the way out (a sentence). Returns nothing when there is room."""
    needed = float(bytes_needed)
    limit = word_limit()
    from ._errors import SimplydataError

    if needed > limit:
        size, most = _two_sizes(needed, limit)
        raise SimplydataError(
            f"{step}() would need about {size} of working memory for {what}, more than one word may use ({most}; "
            f"sdata.use_memory_up_to(gigabytes=) changes that on a big computer), so it stopped before starting. "
            f"{instead}")
    free = _ask_free_memory()
    if free is not None and needed > free / 2:
        size, half = _two_sizes(needed, free / 2)
        raise SimplydataError(
            f"{step}() would need about {size} of working memory for {what}, more than half of the memory this "
            f"computer has free now ({_gigabytes(free)} free, so {half} at most), so it stopped before starting. "
            f"Close other programs and run it again, or this: {instead}")
