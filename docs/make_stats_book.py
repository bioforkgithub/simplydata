"""Build the book "Statistics with simplydata" (docs/stats_book/statistics_book.tex and .pdf).

The book explains every statistics method of simplydata: what it does, when to use it, and how to read the answer.
Everything comes from four places: docs/stats_book/plan.py (the chapters and where each word goes), the chapter files
docs/stats_book/chNN_<name>.py (one Entry per method, written by hand), docs/stats_book/checklist.csv (the topic
checklist, which makes the appendix "Not in simplydata yet") and simplydata itself (it runs every example, and its
registries give the "Underneath" and "Why simplydata chose this" lines).

    python docs/make_stats_book.py              # run every entry's code, write the .tex and compile the PDF
    python docs/make_stats_book.py --tex        # only write the .tex from the outputs already there (fast)
    python docs/make_stats_book.py --no-run     # write the .tex and compile, without running the code again
    python docs/make_stats_book.py --only-run 2/4   # run only part 2 of 4 of the entries (no .tex, no PDF)

An entry's code is never typed anew: it is taken by key from an example that is already tested (Entry.code in
plan.py). Each entry runs in a Python process of its own, with the runner of docs/make_book.py: a line that gives
back a value and prints nothing gets print(...) around it. What it prints goes to docs/stats_book/output/, its
pictures to docs/stats_book/figures/, and the .tex shows them under the code. Only the written chapters are in the
PDF; the cover says how many of the 21 are in this edition. tests/test_stats_book.py checks the plan, the entries
and that the .tex is what this script writes now. The GitHub rebuild (.github/workflows/rebuild-docs.yml) runs it;
the LaTeX build files go to a scratch folder (SIMPLYDATA_LATEX_DIR chooses another).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BOOK = HERE / "stats_book"
TEX = BOOK / "statistics_book.tex"
PDF = BOOK / "statistics_book.pdf"
FIGURES = BOOK / "figures"
OUTPUT = BOOK / "output"

sys.path.insert(0, str(HERE))

import make_book  # noqa: E402  (the runner of the book "Understanding N Packages")
import make_manual  # noqa: E402  (the LaTeX helpers and the preamble of the manual)
from stats_book import glossary, plan  # noqa: E402

esc, listing = make_manual.esc, make_manual.listing


def _whole_numbers(tex: str) -> str:
    """No line break inside a number: make_manual.code() lets a long piece of code break after a dot or a comma, which
    cut "-6.8" and "10,000" in two at the end of a line."""
    return re.sub(r"(?<=\d)([.,])\\allowbreak\{\}(?=\d)", r"\1", tex)


def code(text: str) -> str:
    return _whole_numbers(make_manual.code(text))


def rich(text: str) -> str:
    return _whole_numbers(make_manual.rich(text))


IMPORTANCE = {1: "taught in standard courses and used in most papers", 2: "common in some fields",
              3: "for specialists"}


# ---------------------------------------------------------------- the code of an entry, taken by key
def source_code(source: str) -> str:
    """The code of one source of Entry.code: "help:<learn key>", "underneath:<key>", "steps:<key>",
    "case:<word>|<title>" or "example:<practice table>" (only the line that reads it into table, for an entry whose
    other code is steps of the book that start from a table read before). The line that imports simplydata is left
    out: every entry starts with it."""
    kind, _, key = source.partition(":")
    if kind == "help":
        from simplydata import learn

        text = learn.HELP_EXAMPLES[key]
    elif kind == "underneath":
        from simplydata._underneath import UNDERNEATH

        text = UNDERNEATH[key].ours_code()
    elif kind == "steps":
        text = make_book.steps.STEPS[key].code
    elif kind == "case":
        word, _, title = key.partition("|")
        text = next(c.ours for c in validation_cases() if c.word == word and c.title == title)
    elif kind == "example":
        text = f'table = sdata.get_example("{key}")'
    else:
        raise ValueError(f"{source!r}: an entry's code comes from help:, underneath:, steps:, case: or example:")
    lines = textwrap.dedent(text).strip("\n").splitlines()
    return "\n".join(line for line in lines if line.strip() != "import simplydata as sdata").strip("\n")


def validation_cases() -> list:
    """The cases of the reliability study (validation/cases.py and the files it joins)."""
    sys.path.insert(0, str(ROOT / "validation"))
    import cases

    return cases.CASES


def entry_code(entry: plan.Entry) -> str:
    return "\n".join(source_code(s) for s in entry.code)


# ---------------------------------------------------------------- running the entries
def _output_name(chapter: plan.Chapter, n: int) -> str:
    return f"output/{chapter.folder}/entry{n:02d}.txt"


def _figure_name(chapter: plan.Chapter, n: int, picture: str) -> str:
    return f"figures/{chapter.folder}_entry{n:02d}_{Path(picture).name}"


def run_entry(chapter: plan.Chapter, n: int) -> tuple[list[int], str, list[str]]:
    """Run the code of entry n (1-based) of a chapter here, as one program in a fresh folder."""
    entry = plan.entries(chapter)[n - 1]
    folder = make_book._work_folder().parent / "stats_book" / chapter.folder / f"entry{n:02d}"
    prints, printed, pictures = make_book.run_sources([entry_code(entry)], folder, f"{chapter.folder}/{n}")
    return sorted(prints[0]), printed[0], pictures[0]


def run_entry_alone(chapter: plan.Chapter, n: int) -> tuple[list[int], str, list[str]]:
    """run_entry in a Python process of its own, so what an entry prints never depends on what ran before it."""
    answer = make_book._work_folder() / f"stats_{chapter.folder}_{n:02d}.json"
    answer.unlink(missing_ok=True)
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--run-one", f"{chapter.number}/{n}", str(answer)],
                   check=True, env=make_book._same_numbers_everywhere())
    found = json.loads(answer.read_text(encoding="utf-8"))
    answer.unlink()
    return found


def build_entry(chapter: plan.Chapter, n: int) -> None:
    """Run one entry and keep what it prints and its pictures for the book."""
    _, printed, pictures = run_entry_alone(chapter, n)
    if "is now called" in printed:
        raise SystemExit(f"{chapter.folder}, entry {n}: its code uses an old name: {printed}")
    target = BOOK / _output_name(chapter, n)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.unlink(missing_ok=True)
    if printed:
        target.write_text(printed, encoding="utf-8", newline="\n")
    FIGURES.mkdir(parents=True, exist_ok=True)
    for old in FIGURES.glob(f"{chapter.folder}_entry{n:02d}_*"):
        old.unlink()
    for picture in pictures:
        shutil.copyfile(picture, BOOK / _figure_name(chapter, n, picture))


def all_entries() -> list[tuple[plan.Chapter, int]]:
    return [(c, n) for c in plan.CHAPTERS if c.built for n in range(1, len(plan.entries(c)) + 1)]


def run_entries(part: tuple[int, int] | None = None) -> None:
    jobs = all_entries()
    for chapter, n in jobs if part is None else jobs[part[0] - 1::part[1]]:
        build_entry(chapter, n)
        print(f"  ran {chapter.folder}, entry {n}")


# ---------------------------------------------------------------- plain-English measure (a guide, not a rule)
def readability(text: str) -> tuple[float, float]:
    """(average words per sentence, share of words with 3 syllables or more) of plain text."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    if not sentences or not words:
        return 0.0, 0.0
    long = [w for w in words if len(re.findall(r"[aeiouy]+", w.lower().rstrip("e"))) >= 3]
    return len(words) / len(sentences), len(long) / len(words)


def chapter_text(chapter: plan.Chapter) -> str:
    """All the hand-written text of a chapter (for the plain-English measure and the glossary test)."""
    parts = [chapter.opening]
    for e in plan.entries(chapter):
        parts += [e.question, e.idea, *e.use_when, *e.not_when, e.reading]
    return "\n".join(parts)


# ---------------------------------------------------------------- the LaTeX book
def _authors() -> str:
    """The authors as CITATION.cff names them."""
    text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    given = re.findall(r"given-names:\s*(.+)", text)
    family = re.findall(r"family-names:\s*(.+)", text)
    return ", ".join(f"{f.strip()} {''.join(p[0] for p in g.split())}" for g, f in zip(given, family))


def _built() -> list[plan.Chapter]:
    return [c for c in plan.CHAPTERS if c.built]


def progress_note() -> str:
    """How far the book is, from plan.py: "Chapters 1–2 of 21 are written. New chapters are added one at a time."
    Built chapters in a row from 1 are given as a range; otherwise each is named. When every chapter is written:
    "All 21 chapters are written. New methods are added to their chapters as simplydata gains them." """
    numbers = [c.number for c in _built()]
    total = len(plan.CHAPTERS)
    if numbers and len(numbers) == total:
        return f"All {total} chapters are written. New methods are added to their chapters as simplydata gains them."
    if not numbers:
        written = f"No chapter of the {total} is written yet"
    elif len(numbers) == 1:
        written = f"Chapter {numbers[0]} of {total} is written"
    elif numbers == list(range(1, len(numbers) + 1)):
        written = f"Chapters 1–{numbers[-1]} of {total} are written"
    else:
        written = f"Chapters {make_book._join([str(n) for n in numbers])} of {total} are written"
    return f"{written}. New chapters are added one at a time."


def _title_page() -> str:
    import simplydata

    return r"""
\begin{titlepage}
\begin{tikzpicture}[remember picture,overlay]
  \fill[brand] (current page.north west) rectangle ([yshift=-9.5cm]current page.north east);
\end{tikzpicture}
\vspace*{1.2cm}
{\color{white}\sffamily
{\fontsize{36}{42}\selectfont\bfseries @TITLE@\par}
\vspace{0.6cm}
{\LARGE @SUBTITLE@\par}}
\vspace{3.6cm}
{\sffamily\Large\bfseries\color{brand} @TAGLINE@\par}
\vspace{0.6cm}
{\sffamily\large @EDITION@\par}
\vfill
{\sffamily
\textbf{simplydata version @VERSION@}\\[0.3em]
Text and figures: CC BY 4.0 (\url{https://creativecommons.org/licenses/by/4.0/}). The code: MIT, as simplydata.\\[0.3em]
How to cite: @AUTHORS@. @TITLE@, version @VERSION@. \url{https://github.com/bioforkgithub/simplydata}\\[0.3em]
Made from the code by \code{docs/make\_stats\_book.py}; every example in it was run to make what it prints.\par}
\end{titlepage}
""".replace("@TITLE@", esc(plan.TITLE)).replace("@SUBTITLE@", esc(plan.SUBTITLE)).replace(
        "@TAGLINE@", esc(plan.TAGLINE)).replace("@EDITION@", esc(progress_note())).replace(
        "@VERSION@", esc(simplydata.__version__)).replace("@AUTHORS@", esc(_authors()))


def _count_line(rows: list[dict]) -> str:
    by = {i: sum(r["importance"] == i for r in rows) for i in (1, 2, 3)}
    return f"{len(rows)} methods ({by[1]} {IMPORTANCE[1]}, {by[2]} {IMPORTANCE[2]}, {by[3]} {IMPORTANCE[3]})"


def _chapter_table() -> str:
    rows = [r"\begin{center}\small\begin{tabular}{@{}rp{0.62\textwidth}rl@{}}", r"\toprule",
            r"\textbf{Chapter} & & \textbf{Methods} & \textbf{In this edition} \\", r"\midrule"]
    for c in plan.CHAPTERS:
        rows.append(f"{c.number} & {esc(c.title)} & {len(plan.methods_of(c.number))} & "
                    f"{'written' if c.built else 'coming'} \\\\")
    rows += [r"\bottomrule", r"\end{tabular}\end{center}"]
    return "\n".join(rows)


def _front_matter() -> str:
    methods = [r for r in plan.checklist() if r["status"] != "gap"]
    missing = plan.appendix()
    built = _built()
    edition = (f"This edition holds {make_book._join([f'chapter {c.number} ({c.title})' for c in built])}. "
               if built else "No chapter is written yet: this edition holds the plan of the book and the appendix. ")
    lines = [r"\unchapter{How to read this book}{start:how}", rich(progress_note())]
    lines += [rich(p) for p in plan.FRONT["how"]]
    lines += [r"\unsection{What is in this edition}{start:edition}",
              rich(f"The book has {len(plan.CHAPTERS)} chapters, in the order of a statistics course. Together they "
                   f"explain {_count_line(methods)}. " + edition
                   + ("The chapters, in this order:" if len(built) == len(plan.CHAPTERS)
                      else "The chapters come one at a time, in this order:")),
              _chapter_table(),
              rich(f"The appendix “Not in simplydata yet” lists {len(missing)} more topics. Each line names a "
                   f"package that does it today."),
              r"\tableofcontents"]
    return "\n\n".join(lines)


def _question_table() -> str:
    """"Which method for my question?": one line for each entry of the written chapters."""
    lines = [r"\unchapter{Which method for my question?}{start:questions}", rich(plan.FRONT["questions"]),
             r"\begin{itemize}"]
    for c in _built():
        for n, e in enumerate(plan.entries(c), start=1):
            words = ", ".join(sorted({k.split(" ")[0] for k in e.keys})) or "see the entry"
            lines.append(r"\item " + rich(e.question) + r" \textbf{" + esc(e.title) + "}: " + rich(words)
                         + f" (chapter {c.number}, page " + r"\pageref{entry:" + f"{c.folder}:{n}" + "})")
    lines.append(r"\end{itemize}")
    return "\n".join(lines)


# steps of pandas and NumPy that only get the numbers ready: "SciPy to_numpy(), iloc[]" credited them to SciPy
_PREPARING = {"astype", "to_numpy", "iloc", "loc", "assign", "DataFrame", "Series", "dropna", "to_frame", "factorize",
              "sort_values", "groupby", "agg", "reset_index", "rename", "mean", "std", "column_stack", "drop",
              "map", "set_index", "isin", "where", "crosstab", "get_dummies", "insert", "count", "sum", "abs", "sign",
              "sqrt", "exp", "log", "arange", "linspace", "argmax", "range", "boolean indexing"}


def underneath_text(entry) -> str:
    """The line "Underneath" of the book: underneath_line() without the steps that are not the named library's own."""
    from simplydata._underneath import library_calls, underneath_line

    if entry.compare == "none":
        return underneath_line(entry)
    parts = []
    for library, calls in library_calls(entry):
        if library not in ("pandas", "Polars", "NumPy", "Python"):
            calls = [c for c in calls if not set(re.sub(r"[()\[\]]", "", c).split(".")) <= _PREPARING] or calls
        if calls:
            parts.append(f"{library} " + ", ".join(calls))
    return " · ".join(parts)


def _underneath_lines(entry: plan.Entry) -> list[str]:
    from simplydata._method_basis import BASIS
    from simplydata._underneath import UNDERNEATH

    out = []
    for key in entry.keys:
        if key in UNDERNEATH:
            out.append(r"\par\noindent\textbf{Underneath.} " + code(key) + ": " + rich(underneath_text(UNDERNEATH[key])))
        if key in BASIS:
            b = BASIS[key]
            first = b.default.split(" ", 1)[0]  # the basis often starts mid-sentence ("the Zivot-Andrews test ...")
            same = re.fullmatch(r"As ([\w.]+)\.", b.why)  # "As table.forecast. As table.forecast."
            why = "" if same and same.group(1) in b.default else f" {b.why}"
            default = b.default[0].upper() + b.default[1:] if first.isalpha() and first.islower() else b.default
            out.append(r"\par\noindent\textbf{Why simplydata chose this.} " + rich(default + why))
    return out


# The box "Further explanation": the ideas behind an entry, from zero, for readers new to statistics (skippable)
FURTHER_BOX = r"""\definecolor{furtherbg}{HTML}{EEF3FA}
\definecolor{furtherframe}{HTML}{4A6FA5}
\newtcolorbox{furtherbox}{boxbase,colback=furtherbg,colframe=furtherframe,
  title={\color{furtherframe}Further explanation\par}}"""
FURTHER_SKIP = "New to this? Read on. If you know it, skip to “The idea”."


def further_tex(entry: plan.Entry) -> str:
    """The box "Further explanation" of an entry. \needspace keeps its title with its first lines on one page."""
    return (r"\needspace{9\baselineskip}\begin{furtherbox}\noindent\textit{" + esc(FURTHER_SKIP) + "}"
            + "".join(r"\par\smallskip\noindent " + rich(p) for p in entry.further) + r"\end{furtherbox}")


def further_text(chapter: plan.Chapter) -> str:
    """All the boxes "Further explanation" of a chapter, as plain text (for the plain-English measure)."""
    return "\n".join(p for e in plan.entries(chapter) for p in e.further)


def source_text(text: str) -> str:
    """A reference as the book prints it: no full stop right after a title's own ".", "?" or "!" ("research..",
    "Criterion?." and "Use R!." came from adding the full stop that ends each part of a reference)."""
    return re.sub(r"([.?!])\.(?=\s|$)", r"\1", text)


_NAME = r"[A-Z][^\W\d_]*(?:['’-][A-Z][^\W\d_]*)*"
CITATION = re.compile(rf"\b({_NAME})(?:(?:, and |, & |, | and | & )(?:(?:van|de|der|den|von) )*(?:{_NAME} )?{_NAME})*(?: et al\.)?"
                      r"(?:['’]s?)? \(?((?:1[89]|20)\d\d)\b")


def citations(text: str) -> list[tuple[str, str]]:
    """The works a text names as "Welch 1947", "Fay & Proschan 2010" or "Evans' (1996)": (first author, year). "In
    1994" has the same form; cited_references() keeps only what is a reference."""
    return [(m.group(1), m.group(2)) for m in CITATION.finditer(text)]


def _named(ref, author: str, year: str) -> bool:
    """Is this the work of that first author and year? ref.short: "van Buuren 2018", "Zou & Hastie 2005"."""
    first = re.split(r" & |, | et al", re.sub(r" \d{4}\w?$", "", ref.short))[0]
    return first.split(" ")[-1] == author and re.search(rf"\b{year}[a-z]?$", ref.short) is not None


def entry_text(chapter: plan.Chapter, n: int, entry: plan.Entry) -> str:
    """Everything an entry shows a reader in words: its own text, "Underneath", "Why simplydata chose this" and what
    its code printed."""
    from simplydata._method_basis import BASIS
    from simplydata._underneath import UNDERNEATH, underneath_line

    printed = BOOK / _output_name(chapter, n)
    return "\n".join([entry.question, entry.idea, *entry.use_when, *entry.not_when, entry.reading, *entry.further,
                      *(underneath_line(UNDERNEATH[k]) for k in entry.keys if k in UNDERNEATH),
                      *(f"{BASIS[k].default} {BASIS[k].why}" for k in entry.keys if k in BASIS),
                      printed.read_text(encoding="utf-8") if printed.exists() else ""])


def cited_references(chapter: plan.Chapter, n: int, entry: plan.Entry) -> list[str]:
    """The keys of REFERENCES an entry's "Sources" lists: its own, then every other work its text names, so that a
    reader can find each one. A name with two works of one year is the one the entry's BASIS lists."""
    from simplydata._method_basis import BASIS, REFERENCES

    basis = [r for k in entry.keys if k in BASIS for r in BASIS[k].references]
    out = list(entry.references)
    for author, year in citations(entry_text(chapter, n, entry)):
        if any(_named(REFERENCES[k], author, year) for k in out):
            continue
        found = ([k for k in basis if _named(REFERENCES[k], author, year)]
                 or [k for k in REFERENCES if _named(REFERENCES[k], author, year)])
        out += found[:1]
    return out


# a picture with several panels side by side (wider than this many points; one chart is about 600) gets the full width
# of the text, so that its letters can be read in print
WIDE_PICTURE = 700


def picture_size(picture: Path) -> str:
    """The size of a picture in the book, from the page size (MediaBox) of its PDF."""
    box = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+[\d.]+\s+([\d.]+)", picture.read_bytes())
    wide = box is not None and float(box.group(2)) - float(box.group(1)) > WIDE_PICTURE
    return r"width=\textwidth,height=0.5\textheight" if wide else r"width=0.62\textwidth,height=0.3\textheight"


def made_up_data(source: str) -> list[tuple[str, str]]:
    """[(table, what it holds)] for each made-up practice table that the code of an entry reads, from simplydata's own
    description: entries are looked up one by one, so each says that its data are made up."""
    from simplydata.data import EXAMPLES

    out = []
    for name in dict.fromkeys(re.findall(r'get_example\("(\w+)"\)', source)):
        about = EXAMPLES[name][0]
        if not re.search("made[- ]up", about, flags=re.IGNORECASE):
            continue
        # the first sentence, without the study whose columns it copies and without what the table is for
        text = re.split(r"\.(?=\s+[A-Z])", about.removeprefix("MADE-UP DATA: "))[0].rstrip(".")
        text = re.split(r", with the columns|, like |, for survey", text)[0]
        if not re.search("made[- ]up", text, flags=re.IGNORECASE):
            text = "made-up " + re.sub("^(the|an?) ", "", text)
        out.append((name, text[0].upper() + text[1:]))
    return out


def _entry_tex(chapter: plan.Chapter, n: int, entry: plan.Entry) -> str:
    from simplydata._method_basis import REFERENCES

    def items(lines):
        return r"\begin{itemize}" + "".join(r"\item " + rich(line) for line in lines) + r"\end{itemize}"

    # \needspace keeps the title, "Your question" and the start of the box (or of "The idea") on one page; the headings
    # of the two lists and "In simplydata" keep their first lines with them, as "What it prints" does
    out = [r"\needspace{" + ("16" if entry.further else "8") + r"\baselineskip}\section{" + esc(entry.title)
           + r"}\label{entry:" + f"{chapter.folder}:{n}" + "}",
           r"\noindent\textbf{Your question.} " + rich(entry.question)]
    if made_up := made_up_data(entry_code(entry)):
        out.append(r"\par\noindent\textbf{The data.} " + rich(" ".join(f'"{name}": {text}.' for name, text in made_up)))
    if entry.further:
        out.append(further_tex(entry))
    out += [r"\par\noindent\textbf{The idea.} " + rich(entry.idea),
            r"\par\needspace{4\baselineskip}\noindent\textbf{Use it when}\nopagebreak" + items(entry.use_when),
            r"\par\needspace{4\baselineskip}\noindent\textbf{Do not use it when, and what to use instead}\nopagebreak"
            + items(entry.not_when),
            r"\par\needspace{5\baselineskip}\noindent\textbf{In simplydata}\nopagebreak", listing(entry_code(entry))]
    if (BOOK / _output_name(chapter, n)).exists():
        out.append(r"\printedoutput{" + _output_name(chapter, n) + "}")
    code = entry_code(entry)

    def in_code_order(pic: Path) -> tuple[int, str]:
        """Where the code saves the picture, so the figures come in the order the text reads them."""
        at = code.find('"' + pic.stem.split(f"_entry{n:02d}_", 1)[1] + ".")
        return (at if at >= 0 else len(code), pic.name)

    for pic in sorted(FIGURES.glob(f"{chapter.folder}_entry{n:02d}_*.pdf"), key=in_code_order):
        out.append(r"\begin{center}\includegraphics[" + picture_size(pic) + "]{figures/"
                   + pic.name + r"}\end{center}")
    out += [r"\par\noindent\textbf{Reading the answer.} " + rich(entry.reading), *_underneath_lines(entry),
            r"\par\noindent\textbf{Sources.} " + "; ".join(
                esc(source_text(REFERENCES[k].text)) + " " + r"\url{" + REFERENCES[k].link + "}"
                for k in cited_references(chapter, n, entry))]
    return "\n\n".join(out)


def _chapter_tex(chapter: plan.Chapter) -> str:
    out = [r"\setcounter{chapter}{" + str(chapter.number - 1) + "}",
           r"\chapter{" + esc(chapter.title) + r"}\label{chapter:" + chapter.folder + "}",
           r"\begin{goodtoknow}" + rich(chapter.opening) + r"\end{goodtoknow}"]
    out += [_entry_tex(chapter, n, e) for n, e in enumerate(plan.entries(chapter), start=1)]
    return "\n\n".join(out)


def _appendix() -> str:
    rows = plan.appendix()
    lines = [r"\unchapter{Not in simplydata yet}{start:appendix}", rich(plan.FRONT["appendix"])]
    for c in plan.CHAPTERS:
        here = [r for r in rows if r["chapter"] == c.number]
        if not here:
            continue
        lines += [r"\unsection{" + esc(f"Chapter {c.number}: {c.title}") + "}{appendix:" + c.folder + "}",
                  r"\begin{itemize}"]
        for r in here:
            topic = r["topic"] if r["status"] == "gap" else f"{r['topic']}: {r['missing']} (the rest is in chapter " \
                                                             f"{c.number})"
            lines.append(r"\item " + esc(f"{r['id']}. {topic}. Importance {r['importance']}. ")
                         + r"\textit{Who does it today:} " + rich(r["who_does_it_today"]) + ". "
                         + r"\textit{Learn it:} \url{" + r["learn_here"] + "}. "
                         + r"\textit{How to do it today:} " + rich(r["how_today"]))
        lines.append(r"\end{itemize}")
    return "\n\n".join(lines)


def _glossary() -> str:
    numbers = {c.number for c in _built()}
    terms = sorted(((t, g) for t, g in glossary.TERMS.items() if g.chapter in numbers), key=lambda item: item[0].lower())
    if not terms:
        return ""
    lines = [r"\unchapter{Glossary}{start:glossary}", r"\begin{description}"]
    for name, term in terms:
        also = f" (textbook name: {term.textbook})" if term.textbook else ""
        lines.append(r"\item[" + esc(name) + "] " + rich(f"{term.plain}{also} Chapter {term.chapter}."))
    lines.append(r"\end{description}")
    return "\n".join(lines)


HEADER = """\
% ---------------------------------------------------------------------------------------------
% The book "Statistics with simplydata". This file is made by docs/make_stats_book.py from simplydata's own code,
% docs/stats_book/plan.py, the chapter files, checklist.csv and the outputs in docs/stats_book/output/.
% Do not edit it by hand.
% ---------------------------------------------------------------------------------------------"""


def make() -> str:
    """The whole book as LaTeX text, from the entries and the outputs already written. Runs nothing."""
    preamble = (HERE / "manual" / "preamble.tex").read_text(encoding="utf-8").strip()
    body = [HEADER, preamble,
            FURTHER_BOX, r"\hypersetup{pdftitle={" + esc(plan.TITLE) + r"},pdfsubject={" + esc(plan.SUBTITLE) + "}}",
            r"\begin{document}", r"\frontmatter", _title_page(), _front_matter()]
    if any(plan.entries(c) for c in _built()):
        body.append(_question_table())
    body += [r"\mainmatter", r"\otherchapters"]
    body += [_chapter_tex(c) for c in _built()]
    body += [r"\backmatter", _appendix(), _glossary(), r"\end{document}"]
    return "\n\n".join(b for b in body if b) + "\n"


def compile_pdf() -> None:
    build = make_book.latex_folder()
    env = dict(os.environ, SOURCE_DATE_EPOCH="0", FORCE_SOURCE_DATE="1")
    for run in range(2):
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={build}", TEX.name],
            cwd=BOOK, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if result.returncode != 0:
            log = (build / (TEX.stem + ".log")).read_text(encoding="utf-8", errors="replace")
            print(log[-4000:])
            raise SystemExit(f"pdflatex failed (run {run + 1}); the full log is in {build}")
    shutil.copyfile(build / (TEX.stem + ".pdf"), PDF)


def _print_readability() -> None:
    texts = [("How to read this book", "\n".join(plan.FRONT["how"]))]
    texts += [(f"Chapter {c.number}", chapter_text(c)) for c in _built()]
    texts += [(f"Chapter {c.number}, further explanations", further_text(c)) for c in _built()]
    for name, text in texts:
        words, long = readability(text)
        print(f"  plain English, {name}: {words:.1f} words a sentence, {100 * long:.0f} % long words")


def main(argv: list[str]) -> None:
    if "--run-one" in argv:  # --run-one <chapter>/<entry> <answer.json>: run one entry here (run_entry_alone)
        i = argv.index("--run-one")
        number, _, n = argv[i + 1].partition("/")
        found = run_entry(plan.chapter(int(number)), int(n))
        Path(argv[i + 2]).write_text(json.dumps(found), encoding="utf-8")
        return
    if "--only-run" in argv:
        i = argv.index("--only-run") + 1
        k, _, n = (argv[i] if i < len(argv) else "").partition("/")
        if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
            raise SystemExit("--only-run takes K/N (1 <= K <= N)")
        print(f"Running part {k} of {n} of the statistics book's entries ...")
        run_entries(part=(int(k), int(n)))
        return
    if "--tex" not in argv and "--no-run" not in argv:
        print("Running the entries ...")
        run_entries()
    TEX.write_text(make(), encoding="utf-8", newline="\n")
    print(f"Wrote {TEX}")
    _print_readability()
    if "--tex" in argv:
        return
    print("Compiling the PDF ...")
    compile_pdf()
    print(f"Wrote {PDF}")


if __name__ == "__main__":
    main(sys.argv[1:])
