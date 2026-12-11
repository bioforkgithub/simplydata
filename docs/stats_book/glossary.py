"""The glossary of "Statistics with simplydata": every statistics term of the book, in plain words.

Each term has one or two plain sentences, the chapter where the book first explains it, and, when the book teaches
it under an everyday name, the textbook name it is paired with once (the sampling "wobble" of an average is what
textbooks call its standard error). An entry lists the terms it explains in its `terms` field; tests/test_stats_book.py
checks that each of them is here, and that the textbook name of a term appears exactly once in the written chapters,
next to the everyday name. Terms are added with the chapter that explains them; the book prints the terms of the
chapters already written.
"""

from __future__ import annotations

from typing import NamedTuple


class Term(NamedTuple):
    plain: str          # one or two short sentences, in everyday words
    chapter: int        # the chapter that first explains it
    textbook: str = ""  # the textbook name, when the book uses an everyday name


TERMS: dict[str, Term] = {
    "wobble": Term("How much a number worked out from a sample, such as an average, would move if you took another "
                   "sample of the same size. Bigger samples wobble less.", 3, textbook="standard error"),
}
