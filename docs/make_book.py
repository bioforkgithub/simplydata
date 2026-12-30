"""Build the book "Understanding N Packages" (docs/book/understanding_packages.tex and .pdf) and its programs.

The book has one small program for each job of each package underneath simplydata. Everything comes from three
places: docs/book/plan.py (the chapters, their programs and the words of each program), docs/book/steps.py (the
hand-written text and simplydata lines of every step) and simplydata itself (it runs every step).

    python docs/make_book.py              # write the programs, run them, write the .tex and compile the PDF
    python docs/make_book.py --tex        # only write the .tex from the programs and outputs already there (fast)
    python docs/make_book.py --no-run     # write the .tex and compile, without running the programs again
    python docs/make_book.py --only-run 2/4   # run only part 2 of 4 of the programs (no .tex, no PDF)
    python docs/make_book.py --review FOLDER  # also write the private review copies into FOLDER

Writing a program runs it, step by step: a line that gives back a value and prints nothing gets print(...) around
it, and a word that prints its own answer does not. What each step prints goes to docs/book/output/, its pictures
to docs/book/figures/, and the .tex shows them under the step.

The programs go to programs/<folder>/NN_<job>.py. They use only simplydata words and run on their own. The review
copies are the same programs with an empty "# proposed_command:" line under every step, for the owner to write a
better word into. They are private: --review needs a folder outside programs/, and nothing writes them by default.

N in the title is counted from the plan (plan.package_count()): a package counts when it has a chapter, a program
or a named step. Chapters whose steps are not written yet are left out of the PDF and named as coming next.
tests/test_book.py checks the coverage, the step counts, the words the programs use, and that programs/ is what
this script writes now. The LaTeX build files go to a scratch folder; set SIMPLYDATA_LATEX_DIR to choose another.
"""

from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BOOK = HERE / "book"
PROGRAMS = ROOT / "programs"
TEX = BOOK / "understanding_packages.tex"
PDF = BOOK / "understanding_packages.pdf"
FIGURES = BOOK / "figures"
OUTPUT = BOOK / "output"
SUBTITLE = "One program for every library underneath simplydata"
WIDTH = 110  # comment lines in the programs are wrapped at this many characters

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BOOK))

import make_manual  # noqa: E402  (the LaTeX helpers and the preamble of the manual)
import plan  # noqa: E402
import steps  # noqa: E402

esc, code, rich, listing = make_manual.esc, make_manual.code, make_manual.rich, make_manual.listing


# ---------------------------------------------------------------- the programs
def title() -> str:
    return f"Understanding {plan.package_count()} Packages"


def program_steps(chapter: plan.Chapter, program: plan.Program) -> list[steps.Step]:
    """The steps of one program: reading its practice table (unless its first word does that), one step for each
    word, then its extra steps (ways of working with words already taught)."""
    text = steps.PROGRAMS[f"{chapter.folder}/{program.file}"]
    found = [text.setup] if text.setup else []
    return found + [steps.STEPS[item] for item in program.items] + list(text.extra)


def _comment(text: str) -> list[str]:
    return textwrap.wrap(text, WIDTH, initial_indent="# ", subsequent_indent="# ", break_on_hyphens=False)


def _box_comment(text: str) -> list[str]:
    """A key sentence as a comment block in a program: a frame of + - | around the wrapped text."""
    lines = textwrap.wrap(text, WIDTH - 6)
    inner = max(len(line) for line in lines)
    edge = "# +" + "-" * (inner + 2) + "+"
    return [edge] + [f"# | {line.ljust(inner)} |" for line in lines] + [edge]


def _package(chapter: plan.Chapter) -> str:
    """Whose jobs the chapter shows: its package, or "R" in the R chapters (each step names its R package)."""
    if chapter.key == "R":
        return "R"
    return chapter.packages[0] if chapter.packages else "simplydata"


def _what_for(chapter: plan.Chapter) -> str:
    named = "these R packages are" if chapter.key == "R" else f"{_package(chapter)} is"
    return f"What {named} for: {chapter.what_for}"


def _job_line(chapter: plan.Chapter, step: steps.Step) -> str:
    who = "simplydata's own job" if step.own else f"{step.who or _package(chapter)} job"
    return f"{who}: {step.job}"


def _wrap_print(source: str, starts: set[int]) -> str:
    """Put print(...) around the top-level statements that start on these lines (1-based) of source."""
    tree = ast.parse(source)
    lines = source.splitlines()
    for stmt in reversed(tree.body):
        if stmt.lineno in starts:
            first, last = stmt.lineno - 1, stmt.end_lineno - 1
            for i in range(first + 1, last + 1):
                lines[i] = "      " + lines[i]
            lines[first] = "print(" + lines[first]
            lines[last] = lines[last] + ")"
    return "\n".join(lines)


def program_text(chapter: plan.Chapter, program: plan.Program, prints: list[set[int]], review: bool = False) -> str:
    """The text of one program. prints[i]: the lines of step i that get print(...) around them."""
    number = chapter.programs.index(program) + 1
    text = steps.PROGRAMS[f"{chapter.folder}/{program.file}"]
    package = _package(chapter)
    head = [f'"""{title()}, chapter {chapter.number}: {chapter.title}',
            f"Program {number} of {len(chapter.programs)}: {program.title}", ""]
    head += textwrap.wrap(_what_for(chapter), WIDTH) + [""]
    head += textwrap.wrap(f"What this program does: {text.opening}", WIDTH) + [""]
    head += textwrap.wrap(f"Read it from the first line to the last. Each step says in plain words what it does and "
                          f"which {package} job it is. You do not need to know {package} to read it. Run it with: "
                          f"python programs/{chapter.folder}/{program.file}.py", WIDTH)
    head += ['"""', "import simplydata as sdata", ""]
    body = []
    for n, (step, wrap) in enumerate(zip(program_steps(chapter, program), prints), start=1):
        body += ["", f"# ---- Step {n}: {step.title}"]
        body += _comment(step.text) + _comment(_job_line(chapter, step))
        if step.box:
            body += _box_comment(step.box)
        body += _wrap_print(textwrap.dedent(step.code).strip("\n"), wrap).splitlines()
        if review:
            body.append("# proposed_command:")
    body += ["", "", "# ---- What you learned"] + _comment(text.learned)
    if text.more:
        body += ["#"] + _comment("More ways to use these words: " + text.more)
    return "\n".join(head + body) + "\n"


def notebook_text(chapter: plan.Chapter, program: plan.Program, prints: list[set[int]], printed: list[str]) -> str:
    """The same program as a notebook (programs/<package>/<file>.ipynb): the opening text as a heading cell, then one
    code cell per step with the step's comments on top, as in the .py file, and what the step prints as its output."""
    def cell(kind: str, text: str, out: str = "") -> dict:
        found = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
        if kind == "code":
            found["execution_count"] = None
            found["outputs"] = ([{"name": "stdout", "output_type": "stream", "text": out.splitlines(keepends=True)}]
                                if out else [])
        return found

    number = chapter.programs.index(program) + 1
    text = steps.PROGRAMS[f"{chapter.folder}/{program.file}"]
    package = _package(chapter)
    cells = [cell("markdown", f"# {title()}, chapter {chapter.number}: {chapter.title}\n\n"
                              f"## Program {number} of {len(chapter.programs)}: {program.title}\n\n"
                              f"**{_what_for(chapter).replace(': ', ':** ', 1)}\n\n"
                              f"**What this program does:** {text.opening}\n\n"
                              f"Run the cells from the first to the last (Shift+Enter). Each step says in plain words "
                              f"what it does and which {package} job it is."),
             cell("code", "import simplydata as sdata")]
    for n, (step, wrap, out) in enumerate(zip(program_steps(chapter, program), prints, printed), start=1):
        lines = [f"# ---- Step {n}: {step.title}"] + _comment(step.text) + _comment(_job_line(chapter, step))
        if step.box:
            lines += _box_comment(step.box)
        lines += _wrap_print(textwrap.dedent(step.code).strip("\n"), wrap).splitlines()
        cells.append(cell("code", "\n".join(lines), out))
    learned = f"**What you learned:** {text.learned}"
    if text.more:
        learned += f"\n\nMore ways to use these words: {text.more}"
    cells.append(cell("markdown", learned))
    book = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                                         "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}
    return json.dumps(book, indent=1, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- running a program, step by step
_SAVE = re.compile(r'\.save\("([^"]+)"')
IMAGE_TYPES = ("png", "pdf", "svg", "jpg", "jpeg")


def _work_folder() -> Path:
    base = make_manual._work_folder() / "book"
    base.mkdir(parents=True, exist_ok=True)
    return base


def run_program(chapter: plan.Chapter, program: plan.Program) -> tuple[list[set[int]], list[str], list[list[str]]]:
    """Run the steps of one program in a fresh folder. Gives back, for each step: the lines that need print(...),
    what the step prints (with those prints), and the pictures it saved (file names in that folder, as PDF)."""
    sources = [textwrap.dedent(step.code).strip("\n") for step in program_steps(chapter, program)]
    return run_sources(sources, _work_folder() / chapter.folder / program.file, program.file)


def run_sources(sources: list[str], folder: Path, label: str) -> tuple[list[set[int]], list[str], list[list[str]]]:
    """Run blocks of simplydata code one after another in a fresh folder, as one program (the steps of a program of
    this book, or the code of an entry of the statistics book, docs/make_stats_book.py). Gives back, for each block:
    the lines that need print(...), what it prints (with those prints), and the pictures it saved (as PDF)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # no dates in the pictures; no list of the packages used (it is printed once, when a program ends on its own);
    # the 30-day guide keeps its progress in the program's own folder, never in the home folder of who builds the book
    settings = {"SOURCE_DATE_EPOCH": "0", "SIMPLYDATA_NO_CITE_LIST": "1", "SIMPLYDATA_PROGRESS_FILE": "progress.json"}
    saved = {name: os.environ.get(name) for name in settings}
    os.environ.update(settings)
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    start = Path.cwd()
    space: dict = {"__name__": "__main__"}
    prints, printed, pictures = [], [], []
    os.chdir(folder)
    try:
        exec("import simplydata as sdata", space)
        for source in sources:
            wrap, out = set(), io.StringIO()
            for stmt in ast.parse(source).body:
                piece = ast.get_source_segment(source, stmt)
                piece = make_manual._as_pdf(piece)
                with contextlib.redirect_stdout(out), warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    if isinstance(stmt, ast.Expr):
                        before = out.tell()
                        value = eval(compile(piece, f"<{label}>", "eval"), space)
                        # a word that gives back its own table, chart or numbers prints nothing more; a plain value
                        # (a number, a word, True or False) is always printed, even when Python shares it with a
                        # variable (small whole numbers such as 4 are one object in Python)
                        plain = isinstance(value, (bool, int, float, complex, str, bytes))
                        own = not plain and any(value is v for v in space.values())
                        if out.tell() == before and value is not None and not own:
                            wrap.add(stmt.lineno)
                            print(value)
                    else:
                        exec(compile(piece, f"<{label}>", "exec"), space)
            prints.append(wrap)
            printed.append(make_manual._clean_output(out.getvalue()))
            pictures.append([f"{stem}.pdf" for stem, kind in make_manual.saved_images(source) if kind != "gif"])
    finally:
        plt.close("all")
        os.chdir(start)
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    return prints, printed, [[str(folder / p) for p in pics] for pics in pictures]


def run_program_alone(chapter: plan.Chapter, program: plan.Program) -> tuple[list[set[int]], list[str], list[list[str]]]:
    """run_program in a Python process of its own, started as a script, the way a reader runs the program (python
    programs/<folder>/<file>.py). So what a program prints never depends on what ran before it in the same process:
    the rebuild runs many programs one after another, the drift test runs each after other tests (R's session, the
    R packages attached, pandas' view of an interactive session, which decides how wide tables are wrapped)."""
    answer = _work_folder() / f"{chapter.folder}__{program.file}.json"
    answer.unlink(missing_ok=True)
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--run-one", f"{chapter.folder}/{program.file}",
                    str(answer)], check=True, env=_same_numbers_everywhere())
    prints, printed, pictures = json.loads(answer.read_text(encoding="utf-8"))
    answer.unlink()
    return [set(lines) for lines in prints], printed, pictures


def _same_numbers_everywhere() -> dict:
    """The environment of a program's process. OpenBLAS (under NumPy, and under R) picks its maths kernels for the
    processor it runs on, and different kernels round differently in the last digits. That can change a step whose
    numbers pass through many small model fits: GitHub gave the rebuild and the tests different processors, and
    multiple imputation's filled-in values (predictive mean matching picks the nearest donors) came out different
    (95 % CI 0.802 against 0.801). The book's programs therefore always use the Haswell kernels (AVX2, which every
    x86-64 runner has), so the rebuild and the drift test print the same numbers on any x86-64 machine."""
    import platform

    env = dict(os.environ)
    if platform.machine().lower() in ("x86_64", "amd64"):
        env["OPENBLAS_CORETYPE"] = "Haswell"
    return env


def _run_one(argv: list[str]) -> None:
    """--run-one <folder>/<file> <answer.json>: run one program here and write what run_program gives back."""
    i = argv.index("--run-one")
    folder, _, file = argv[i + 1].partition("/")
    chapter = plan.chapter(folder)
    program = next(p for p in chapter.programs if p.file == file)
    prints, printed, pictures = run_program(chapter, program)
    Path(argv[i + 2]).write_text(json.dumps([[sorted(s) for s in prints], printed, pictures]), encoding="utf-8")


def _output_name(chapter: plan.Chapter, program: plan.Program, n: int) -> str:
    return f"output/{chapter.folder}/{program.file}/step{n:02d}.txt"


def _figure_name(chapter: plan.Chapter, program: plan.Program, n: int, picture: str) -> str:
    return f"figures/{chapter.folder}_{program.file}_step{n:02d}_{Path(picture).name}"


def build_program(chapter: plan.Chapter, program: plan.Program, review_folder: Path | None = None,
                  keep: bool = True) -> tuple[str, str]:
    """Run one program, write it to programs/ as a .py file and a notebook (and its review copy), keep its outputs
    and pictures for the book. Gives back the program's text and its notebook. keep=False only gives them back (the
    drift test)."""
    prints, printed, pictures = run_program_alone(chapter, program)
    text = program_text(chapter, program, prints)
    notebook = notebook_text(chapter, program, prints, printed)
    if not keep:
        return text, notebook
    target = PROGRAMS / chapter.folder / f"{program.file}.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    target.with_suffix(".ipynb").write_text(notebook, encoding="utf-8", newline="\n")
    out_folder = OUTPUT / chapter.folder / program.file
    if out_folder.exists():
        shutil.rmtree(out_folder)
    out_folder.mkdir(parents=True)
    for old in FIGURES.glob(f"{chapter.folder}_{program.file}_step*"):
        old.unlink()
    FIGURES.mkdir(parents=True, exist_ok=True)
    for n, (out, pics) in enumerate(zip(printed, pictures), start=1):
        if out:
            (BOOK / _output_name(chapter, program, n)).write_text(out, encoding="utf-8", newline="\n")
        for pic in pics:
            shutil.copyfile(pic, BOOK / _figure_name(chapter, program, n, pic))
    if review_folder is not None:
        copy = review_folder / chapter.folder / f"{program.file}_review.py"
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_text(program_text(chapter, program, prints, review=True), encoding="utf-8", newline="\n")
    return text, notebook


def built_programs() -> list[tuple[plan.Chapter, plan.Program]]:
    return [(c, p) for c in plan.CHAPTERS if c.built for p in c.programs]


def run_programs(part: tuple[int, int] | None = None, review_folder: Path | None = None) -> None:
    jobs = built_programs()
    selected = jobs if part is None else jobs[part[0] - 1::part[1]]
    for chapter, program in selected:
        build_program(chapter, program, review_folder)
        print(f"  wrote programs/{chapter.folder}/{program.file}.py and .ipynb")


# ---------------------------------------------------------------- the LaTeX book
_STEP = re.compile(r"^# ---- Step (\d+): ")


def program_code_by_step(chapter: plan.Chapter, program: plan.Program) -> list[str]:
    """The simplydata lines of each step, as the written program has them (with their print(...))."""
    path = PROGRAMS / chapter.folder / f"{program.file}.py"
    found: list[list[str]] = []
    # a line of code can itself be a comment (a word the reader tries alone): it belongs to the book too
    comments = [{line for line in textwrap.dedent(step.code).splitlines() if line.startswith("#")}
                for step in program_steps(chapter, program)]
    for line in path.read_text(encoding="utf-8").splitlines():
        if _STEP.match(line):
            found.append([])
        elif line.startswith("# ---- What you learned"):
            break
        elif found and line and (not line.startswith("#") or line in comments[len(found) - 1]):
            found[-1].append(line)
    return ["\n".join(lines) for lines in found]


def _title_page() -> str:
    import simplydata

    return r"""
\begin{titlepage}
\begin{tikzpicture}[remember picture,overlay]
  \fill[brand] (current page.north west) rectangle ([yshift=-9.5cm]current page.north east);
\end{tikzpicture}
\vspace*{1.2cm}
{\color{white}\sffamily
{\fontsize{40}{46}\selectfont\bfseries @TITLE@\par}
\vspace{0.6cm}
{\LARGE @SUBTITLE@\par}}
\vspace{3.6cm}
{\sffamily\Large\bfseries\color{brand} Small programs, one job each, in simple English. Each step says which job of
which package simplydata does for you, so you learn the packages while you use plain words.\par}
\vspace{0.8cm}
\begin{lstlisting}[style=title]
import simplydata as sdata

table = sdata.get_example("marks")
table.keep_rows_where("marks", is_above=50)
table.find_average_of("marks", for_each_group_in="subject")
\end{lstlisting}
\vfill
{\sffamily
\textbf{simplydata version @VERSION@}\\[0.3em]
Open source (MIT licence): \url{https://github.com/bioforkgithub/simplydata}\\[0.3em]
Made from the code by \code{docs/make\_book.py}; every program in it was run to make what it prints.\par}
\end{titlepage}
""".replace("@TITLE@", esc(title())).replace("@SUBTITLE@", esc(SUBTITLE)).replace(
        "@VERSION@", esc(simplydata.__version__))


def _join(names: list[str]) -> str:
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else "".join(names)


def _front_matter() -> str:
    python, r = plan.packages_taught()
    built = [c for c in plan.CHAPTERS if c.built]
    pending = [c for c in plan.CHAPTERS if not c.built]
    n_programs = sum(len(c.programs) for c in plan.CHAPTERS)
    lines = [r"\unchapter{How to read this book}{start:how}",
             rich(steps.FRONT["how"]),
             r"\unsection{What a step looks like}{start:step}",
             rich(steps.FRONT["step"]),
             listing('# ---- Step 2: Keep the rows that match a condition\n'
                     '# This keeps only the rows where the mark is above 50. simplydata says how many rows it kept.\n'
                     '# pandas job: choosing the rows of a table that match a condition (filtering rows).\n'
                     'table.keep_rows_where("marks", is_above=50)'),
             rich(steps.FRONT["print"]),
             r"\unsection{Why " + esc(str(plan.package_count())) + r" packages}{start:n}",
             rich(f"This book teaches {plan.package_count()} packages: {len(python)} Python packages "
                  f"({_join(python)}) and {len(r)} R packages. A package counts when it has a chapter, a program or "
                  f"a step of its own. The number is counted from the plan of the book each time the book is made, "
                  f"so it always matches what is inside. Small helper packages that only read or write a kind of "
                  f"file are not counted. The R packages are named in the chapters about R."),
             r"\unsection{What is in this edition}{start:edition}",
             rich(f"The plan of the book has {len(plan.CHAPTERS)} chapters with {n_programs} programs. "
                  f"This edition holds {_join([f'Chapter {c.number} ({c.title})' for c in built])}.")
             + (rich(" The other chapters come next, in this order: ")
                + _join([esc(f"{c.number} {c.title}") for c in pending]) + "." if pending else ""),
             r"\tableofcontents",
             ]
    return "\n\n".join(lines)


def _step_tex(chapter: plan.Chapter, program: plan.Program, n: int, step: steps.Step, source: str) -> str:
    out = [r"\par\needspace{8\baselineskip}\vspace{0.5em}\noindent{\sffamily\bfseries\color{brand}Step "
           + str(n) + ": " + esc(step.title) + r"}\par\nopagebreak",
           rich(step.text),
           r"\par\noindent{\sffamily\small\color{inkgrey}" + rich(_job_line(chapter, step)) + r"}\par\nopagebreak",
           *([r"\begin{keyidea}" + rich(step.box) + r"\end{keyidea}"] if step.box else []),
           listing(source)]
    if (BOOK / _output_name(chapter, program, n)).exists():
        out.append(r"\printedoutput{" + _output_name(chapter, program, n) + "}")
    for pic in sorted(FIGURES.glob(f"{chapter.folder}_{program.file}_step{n:02d}_*.pdf")):
        out.append(r"\begin{center}\includegraphics[width=0.62\textwidth,height=0.3\textheight]{figures/"
                   + pic.name + r"}\end{center}")
    return "\n".join(out)


def _program_tex(chapter: plan.Chapter, program: plan.Program) -> str:
    number = chapter.programs.index(program) + 1
    text = steps.PROGRAMS[f"{chapter.folder}/{program.file}"]
    out = [r"\section{" + esc(program.title) + "}",
           r"\noindent{\sffamily\small\color{inkgrey}Program " + f"{number} of {len(chapter.programs)}: "
           + code(f"programs/{chapter.folder}/{program.file}.py") + r"}\par\medskip",
           rich(text.opening)]
    sources = program_code_by_step(chapter, program)
    for n, (step, source) in enumerate(zip(program_steps(chapter, program), sources), start=1):
        out.append(_step_tex(chapter, program, n, step, source))
    learned = rich(text.learned)
    if text.more:
        learned += r"\par\smallskip " + rich("More ways to use these words: " + text.more)
    out.append(r"\begin{learnedbox}" + learned + r"\end{learnedbox}")
    return "\n\n".join(out)


def _chapter_tex(chapter: plan.Chapter) -> str:
    out = [r"\setcounter{chapter}{" + str(chapter.number - 1) + "}",
           r"\chapter{" + esc(chapter.title) + r"}\label{chapter:" + chapter.folder + "}",
           r"\begin{goodtoknow}" + rich(_what_for(chapter)) + r"\end{goodtoknow}",
           rich(steps.CHAPTERS[chapter.folder])]
    out += [_program_tex(chapter, p) for p in chapter.programs]
    return "\n\n".join(out)


HEADER = """\
% ---------------------------------------------------------------------------------------------
% The book "Understanding N Packages". This file is made by docs/make_book.py from simplydata's own code,
% docs/book/plan.py, docs/book/steps.py and the programs in programs/. Do not edit it by hand.
% ---------------------------------------------------------------------------------------------"""


def make() -> str:
    """The whole book as LaTeX text, from the programs and outputs already written. Runs nothing."""
    preamble = (HERE / "manual" / "preamble.tex").read_text(encoding="utf-8").strip()
    body = [HEADER, preamble,
            r"\hypersetup{pdftitle={" + esc(title()) + r"},pdfsubject={" + esc(SUBTITLE) + "}}",
            r"\newtcolorbox{learnedbox}{boxbase,colback=brandlight,colframe=brand,title={What you learned\par}}",
            r"\newtcolorbox{keyidea}{boxbase,colback=trybg,colframe=tryframe,fontupper=\sffamily\bfseries\large,"
            r"title={\color{tryframe}Remember\par}}",
            r"\begin{document}", r"\frontmatter", _title_page(), _front_matter(), r"\mainmatter",
            r"\otherchapters"]
    body += [_chapter_tex(c) for c in plan.CHAPTERS if c.built]
    body += [r"\end{document}"]
    return "\n\n".join(body) + "\n"


def latex_folder() -> Path:
    build = Path(os.environ.get("SIMPLYDATA_LATEX_DIR") or _work_folder() / "latex")
    build.mkdir(parents=True, exist_ok=True)
    return build


def compile_pdf() -> None:
    build = latex_folder()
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


def _review_folder(argv: list[str]) -> Path | None:
    if "--review" not in argv:
        return None
    i = argv.index("--review") + 1
    if i >= len(argv) or argv[i].startswith("--"):
        raise SystemExit("--review takes the folder for the private review copies")
    folder = Path(argv[i]).resolve()
    inside = folder == ROOT or ROOT in folder.parents
    if inside and folder.relative_to(ROOT).parts[:1] != ("design_evidence_private",):
        raise SystemExit("The review copies are private: give a folder in design_evidence_private/ (never pushed) "
                         "or outside this repository")
    return folder


def main(argv: list[str]) -> None:
    if "--run-one" in argv:
        _run_one(argv)
        return
    review = _review_folder(argv)
    if "--only-run" in argv:
        i = argv.index("--only-run") + 1
        k, _, n = (argv[i] if i < len(argv) else "").partition("/")
        if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
            raise SystemExit("--only-run takes K/N (1 <= K <= N)")
        print(f"Running part {k} of {n} of the programs ...")
        run_programs(part=(int(k), int(n)), review_folder=review)
        return
    if "--tex" not in argv and "--no-run" not in argv:
        print("Writing and running the programs ...")
        run_programs(review_folder=review)
    TEX.parent.mkdir(exist_ok=True)
    TEX.write_text(make(), encoding="utf-8", newline="\n")
    print(f"Wrote {TEX}")
    if "--tex" in argv:
        return
    print("Compiling the PDF ...")
    compile_pdf()
    print(f"Wrote {PDF}")


if __name__ == "__main__":
    main(sys.argv[1:])
