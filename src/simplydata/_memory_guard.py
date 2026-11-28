"""The memory guard: a word that would need a lot of working memory stops with a plain sentence before it starts.

Some calculations grow with the square of the rows (a distance for every pair of rows) or with rows x resamples
(the bootstrap, shuffling). On a big table they can fill the computer's memory and freeze it. The guard has two
parts, and the parent library still does all the maths:

* batch_for(n): for SciPy's resampling (bootstrap, permutation_test, PermutationMethod, MonteCarloMethod), how many
  resamples to hand SciPy at a time, so a batch holds about 256 MB. SciPy's batch= gives the same answer whatever
  the batch (the same random draws in the same order); only the memory changes.
* need_memory(step, bytes_needed, what, instead): called BEFORE a big allocation with an estimate of its size. It
  refuses with a SimplydataError when the estimate is above the fixed limit for one word (2 GB of working memory,
  the same on every computer, so an answer never depends on the machine it ran on), or above half of the memory
  that is free now (so the computer keeps memory for everything else). The sentence names the size in GB, what
  was to be made (rows, pairs) and the way out.

pairs(n, m) and pair_bytes(n, m, bytes_per_pair, copies) turn rows into the estimate that need_memory takes.

The fixed limit can be raised for one Python session with _set_word_limit(gigabytes=); its public name is still
to be chosen with the naming method (the owner approves it), so it is internal for now.

This file imports nothing from simplydata at the top: the SymPy helper process (_sympy_worker.py) loads it on its
own to read the free memory. Nothing is written, logged or sent anywhere: the guard only reads how much memory
the computer has free.
"""

from __future__ import annotations

import math
import os
import sys

GIGABYTE = 1024 ** 3
MEGABYTE = 1024 ** 2

WORD_LIMIT = 2 * GIGABYTE  # the fixed working-memory limit for one word (the same on every computer)
BATCH_BUDGET = 256 * MEGABYTE  # the memory one batch of resamples may hold
BYTES_PER_RESAMPLED_VALUE = 16  # SciPy keeps an index (8 bytes) and the value drawn (8 bytes) per value
UNKNOWN_FREE_MEMORY = 2 * GIGABYTE  # what the SymPy helper assumes when the computer cannot be asked

_word_limit = [WORD_LIMIT]  # the limit in force (raised for the session by _set_word_limit)


def _ask_free_memory() -> int | None:
    """The memory this computer has free now, in bytes (Windows: available physical memory; Linux: MemAvailable;
    elsewhere the available pages), or None when the computer cannot be asked (macOS)."""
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
        if os.path.exists("/proc/meminfo"):
            with open("/proc/meminfo", encoding="ascii") as info:
                for line in info:
                    if line.startswith("MemAvailable:"):
                        return int(line.split()[1]) * 1024
        return int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES"))
    except (AttributeError, OSError, ValueError):  # pragma: no cover - no way to ask (macOS has no such page count)
        return None


def _memory_free_now() -> int:
    """The memory this computer has free now; 2 GB when it cannot be asked (the SymPy helper then takes its
    smallest limit, 1 GB)."""
    free = _ask_free_memory()
    return UNKNOWN_FREE_MEMORY if free is None else free


def _set_word_limit(gigabytes=None) -> None:
    """Raise (or lower) the fixed working-memory limit of one word for this Python session; None puts back 2 GB.
    Internal: the public word for it waits for its name (naming method, owner approval)."""
    if gigabytes is None:
        _word_limit[0] = WORD_LIMIT
        return
    if isinstance(gigabytes, bool) or not isinstance(gigabytes, (int, float)) or not math.isfinite(gigabytes) \
            or gigabytes <= 0:
        from ._errors import SimplydataError

        raise SimplydataError("gigabytes= needs a number above 0, such as gigabytes=8 (the working memory one word "
                              "may use).")
    _word_limit[0] = int(gigabytes * GIGABYTE)


def word_limit() -> int:
    """The working-memory limit of one word now, in bytes (2 GB unless raised for the session)."""
    return _word_limit[0]


def pairs(n: int, m: int | None = None) -> int:
    """The number of pairs: every pair of n rows once (n (n - 1) / 2), or every row of n with every row of m."""
    n = int(n)
    return n * (n - 1) // 2 if m is None else n * int(m)


def pair_bytes(n: int, m: int | None = None, bytes_per_pair: int = 8, copies: int = 1) -> int:
    """The bytes for one number per pair (8 bytes each by default), times the copies made at the same time."""
    return pairs(n, m) * int(bytes_per_pair) * int(copies)


def batch_for(n: int, bytes_per_item: int = BYTES_PER_RESAMPLED_VALUE, budget: int | None = None) -> int:
    """How many resamples of n values to hand SciPy at a time (its batch=), so that one batch holds about budget
    bytes (256 MB): at least 1. SciPy gives the same answer for every batch; only the memory changes."""
    budget = BATCH_BUDGET if budget is None else int(budget)
    return max(1, budget // max(1, int(n) * int(bytes_per_item)))


def _gigabytes(size: float) -> str:
    """A size in bytes as plain GB text: "3.2 GB", "0.4 GB", "less than 0.1 GB"."""
    value = size / GIGABYTE
    if value < 0.1:
        return "less than 0.1 GB"
    return f"{value:,.0f} GB" if value >= 100 else f"{value:,.1f} GB"


def need_memory(step: str, bytes_needed: float, what: str, instead: str) -> None:
    """Stop before a big allocation that would need more working memory than one word may use (2 GB, the same on
    every computer) or more than half of the memory free now. step names the word ("add_clusters"), what says what
    was to be made, with the rows or pairs ("a distance for each of the 450 million pairs of the 30,000 rows"), and
    instead gives the way out (a sentence). Returns nothing when there is room."""
    needed = float(bytes_needed)
    limit = word_limit()
    from ._errors import SimplydataError

    if needed > limit:
        raise SimplydataError(
            f"{step}() would need about {_gigabytes(needed)} of working memory for {what}, more than one word may "
            f"use ({_gigabytes(limit)}), so it stopped before starting. {instead}")
    free = _ask_free_memory()
    if free is not None and needed > free / 2:
        raise SimplydataError(
            f"{step}() would need about {_gigabytes(needed)} of working memory for {what}, more than half of the "
            f"memory this computer has free now ({_gigabytes(free)} free), so it stopped before starting. Close "
            f"other programs and run it again, or this: {instead}")
