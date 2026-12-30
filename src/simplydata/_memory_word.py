"""sdata.use_memory_up_to(gigabytes=): how much working memory one word may use (the memory guard's limit).

The guard itself is _memory_guard.py. This word only changes its limit for the Python session; it never changes an
answer.
"""

from __future__ import annotations

from . import _memory_guard
from ._errors import friendly


@friendly
def use_memory_up_to(gigabytes=None) -> None:
    """Let each word use up to this much working memory, for this Python session. sdata.use_memory_up_to(gigabytes=8)

    A word that would need more than 2 GB (1 GB = 1,000,000,000 bytes) stops with a plain sentence before it
    starts, so a big table never freezes your computer. On a computer with plenty of memory,
    gigabytes=8 (any number from 0.001) lets bigger jobs run. The answers never change: this only decides whether
    a big job runs. A word never takes more than half of the memory that is free at the time either, so with less
    than 4 GB free the limit is below 2 GB.
    sdata.use_memory_up_to() with no number puts back the usual 2 GB.
    """
    _memory_guard._set_word_limit(gigabytes)
    limit = _memory_guard._gigabytes(_memory_guard.word_limit(), 3).replace(".000 GB", " GB")
    if gigabytes is None:
        print(f"Each word may use up to {limit} of working memory again (the usual limit).")
    else:
        print(f"Each word may now use up to {limit} of working memory (never more than half of the memory free at "
              "the time); the answers never change, this only lets bigger jobs run. sdata.use_memory_up_to() puts "
              "back the usual 2 GB.")
