"""What simplydata handles stays complete and true, and the motto is the same everywhere.

The README keeps a short "What simplydata handles" section (the counts and how much is checked); the full lists
are in docs/what_simplydata_handles.md. Required for every batch of new words: each R package simplydata runs (any
packages=(...), r_packages=(...), need_r(...) or table of R code in src) must be in that page's table of R
packages it runs; each R package that only the tests (conftest.R_PACKAGES) or the reliability study
(validation/*.py) load must be in the table of packages used only to check; each Python package of pyproject.toml
must be in the Python table. The README summary's counts of words, options, R packages and reliability checks
must match the code.
"""

import inspect
import re
from pathlib import Path

from conftest import R_PACKAGES

from simplydata import learn

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
HANDLES_PAGE = "docs/what_simplydata_handles.md"
HANDLES = (ROOT / HANDLES_PAGE).read_text(encoding="utf-8")
MOTTO = ("Learn basic Python, and simplydata takes you from your first table to sound statistics, "
         "in plain words, with its results checked against the field's standard tools.")
OLD_MOTTO = "publication-ready"
# R's own packages come with R; they are not listed
R_BASE = {"base", "stats", "utils", "methods", "graphics", "grDevices", "splines", "grid", "tools", "parallel",
          "stats4", "tcltk", "datasets", "compiler"}
NAME = re.compile(r"^[A-Za-z][A-Za-z0-9.]*$")
PACKAGES_CALL = re.compile(r"(?<![A-Za-z_])(?:(?:r_)?packages|ours_r)\s*(?:=|\+=)\s*\(([^)]*)\)")
RUN_TABLE = ("R packages that simplydata runs", "R packages used only to check")
CHECK_TABLE = ("R packages used only to check", "## By task")
PYTHON_TABLE = ("Python packages:", "R packages that simplydata runs")


def _section(start: str, end: str, text: str = HANDLES) -> str:
    return text[text.index(start):text.index(end)]


def _names(text: str) -> set:
    return {n for n in re.findall(r'"([^"]+)"', text) if NAME.match(n)}


def _checking_packages() -> set:
    """Every R package the tests (conftest.R_PACKAGES) and the reliability study (validation/*.py) load."""
    found = set(R_PACKAGES)
    for path in (ROOT / "validation").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for group in re.findall(r"r_packages\s*=\s*\(([^)]*)\)", text):
            found |= _names(group)
        for group in re.findall(r'\(\(("[^"]+"(?:\s*,\s*"[^"]+")*),?\)\s*,', text):  # the datasets' R loaders
            found |= _names(group)
    return found - R_BASE


def _run_packages_in(text: str, known: set) -> set:
    """The R packages one source file runs. Read from the places that load R packages, never from a string that
    only happens to be an R package's name (get_column("signal") is a column, not R's signal package):
    - packages=(...), r_packages=(...) and ours_r=(...) (PACKAGES_CALL);
    - the first argument of need_r(...) and _need(...), the calls that load R packages before R code runs;
    - a real tuple or list in the code (Python's own parse, so ("signal") in a call is no tuple) made only of known
      R package names: the tables of R code and its packages (post_hoc._R_CODE, models_r.FIT_PACKAGES ...)."""
    import ast

    found = set()
    for group in PACKAGES_CALL.findall(text):
        found |= _names(group)
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Call) and node.args:
            called = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
            first = node.args[0]
            if called in ("need_r", "_need") and isinstance(first, (ast.Tuple, ast.List, ast.Set)):
                found |= {e.value for e in first.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)
                          and NAME.match(e.value)}
        if isinstance(node, (ast.Tuple, ast.List)) and node.elts:
            names = [e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            if len(names) == len(node.elts) and all(n in known for n in names):
                found |= set(names)
    return found - R_BASE


def _run_packages(known: set) -> set:
    """The R packages simplydata itself runs (_run_packages_in, over every file of src)."""
    found = set()
    for path in (ROOT / "src" / "simplydata").rglob("*.py"):
        found |= _run_packages_in(path.read_text(encoding="utf-8"), known)
    return found


def test_run_scan_finds_every_way_src_loads_an_r_package_and_no_column_name():
    """The scan of the R packages simplydata runs is not weaker than before: each real way of loading an R package
    is found, and a string that is only a name (a column, a word) is not."""
    known = {"fakepkg", "otherpkg", "MASS"}
    assert _run_packages_in('need_r(["fakepkg"], "a fake test")', known) == {"fakepkg"}
    assert _run_packages_in('_need(("fakepkg", "otherpkg"), "x")', known) == {"fakepkg", "otherpkg"}
    assert _run_packages_in('r_call("x", packages=("fakepkg",))', known) == {"fakepkg"}
    assert _run_packages_in('Case("w", r_packages=("fakepkg",), ours_r=("otherpkg",))', known) == {"fakepkg",
                                                                                                  "otherpkg"}
    assert _run_packages_in('CODE = {"a": ("library(x)", ("fakepkg",))}', known) == {"fakepkg"}
    assert _run_packages_in('FIT = {"negbin": ("MASS",), "multinom": ["otherpkg"]}', known) == {"MASS", "otherpkg"}
    assert _run_packages_in('x = ("fakepkg", "otherpkg")', known) == {"fakepkg", "otherpkg"}
    # a name in a call, or a tuple with something that is not an R package, is not a package simplydata runs
    assert _run_packages_in('table.get_column("fakepkg"); f("fakepkg"); t = ("fakepkg", "time")', known) == set()


def test_run_scan_still_finds_every_package_of_the_runs_table():
    """Every R package in the table of packages simplydata runs is still found by the scan of src."""
    run = _run_packages(_checking_packages())
    listed = _first_column(*RUN_TABLE) & (_checking_packages() | run)
    assert listed <= run, sorted(listed - run)
    assert {"FSA", "ca", "nnet", "rstatix"} <= run  # found only in tables of R code and in _need((...))


def _first_column(start: str, end: str) -> set:
    rows = [line for line in _section(start, end).splitlines() if line.startswith("| ") and "---" not in line]
    return set(re.findall(r"[A-Za-z][A-Za-z0-9.-]*", " ".join(row.split("|")[1] for row in rows)))


def test_every_r_package_simplydata_runs_is_in_the_packages_table():
    run = _run_packages(_checking_packages())
    missing = sorted(run - _first_column(*RUN_TABLE), key=str.lower)
    assert not missing, f"add these R packages to the README's table of R packages simplydata runs: {missing}"
    assert {"lme4", "metafor", "vegan", "rstatix", "nnet"} <= run  # the scan finds both kinds of place
    assert f"{len(run)} R packages that it runs" in README


def test_every_r_package_used_only_for_checking_is_listed():
    checking = _checking_packages()
    run = _run_packages(checking)
    listed = _first_column(*CHECK_TABLE)
    missing = sorted((checking - run) - listed, key=str.lower)
    assert not missing, f"add these R packages to the README's table of packages used only to check: {missing}"
    assert f"and {len(checking - run)} more used only to check its answers" in README
    wrong = sorted(listed & run, key=str.lower)
    assert not wrong, f"simplydata runs these, so they belong in the table of R packages it runs: {wrong}"


def test_every_python_package_is_in_the_packages_table():
    import tomllib

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    wanted = list(project["dependencies"])
    for extra, packages in project["optional-dependencies"].items():
        if extra != "test":
            wanted += packages
    names = {re.split(r"[<>=!~\[ ]", w, maxsplit=1)[0].lower() for w in wanted}
    listed = {n.lower() for n in _first_column(*PYTHON_TABLE)}
    listed |= {n.removeprefix("python-") for n in listed}  # python-control is installed as "control"
    missing = sorted(names - listed)
    assert not missing, f"add these Python packages to the README's Python table: {missing}"
    assert f"{len(names)} Python packages" in README


def test_package_counts_on_the_handles_page_match_the_code():
    """The reduction table of docs/what_simplydata_handles.md counts the packages the same way as the README."""
    import tomllib

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    wanted = list(project["dependencies"])
    for extra, packages in project["optional-dependencies"].items():
        if extra != "test":
            wanted += packages
    python = len({re.split(r"[<>=!~\[ ]", w, maxsplit=1)[0].lower() for w in wanted})
    checking = _checking_packages()
    run = _run_packages(checking)
    assert (f"| {python + len(run)} packages run by simplydata ({python} Python, {len(run)} R), plus "
            f"{len(checking - run)} R ones that only check its answers, in Python and R |") in HANDLES


def _options_of(func):
    out = []
    for p in inspect.signature(func).parameters.values():
        if p.name == "self" or p.kind is p.VAR_KEYWORD or (p.kind is p.VAR_POSITIONAL and p.name == "extra"):
            continue
        if p.kind is not p.VAR_POSITIONAL and p.default is not p.empty:
            out.append(p.name)
    return out


def _update_counts():
    """validation/update_readme_counts.py, the script that writes these numbers."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("update_readme_counts", ROOT / "validation" / "update_readme_counts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _study_cases() -> int:
    return _update_counts().study_counts()["cases"]


def test_every_count_of_the_study_is_the_same_on_both_pages():
    """README.md said 5 made-up cases and validation/README.md 6, and 715 of 772 words here but 709 of 766 there: the
    script now writes the numbers of both pages, and nothing is left to change."""
    script = _update_counts()
    old = {path: path.read_text(encoding="utf-8") for path in script.FILES}
    assert ROOT / "validation" / "README.md" in old
    assert script.update(dict(old), script.counts()) == old, "run python validation/update_readme_counts.py"


def test_the_readme_links_what_the_study_does_not_show():
    page = (ROOT / "validation" / "README.md").read_text(encoding="utf-8")
    assert "### What this study does not show" in page
    assert "validation/README.md#what-this-study-does-not-show" in _section("### Can I trust it?", "## Learn: lessons", README)


def test_summary_counts_match_the_code():
    words = sum(1 for _, keys in learn.GROUPS for key in keys if learn._kind(key) != "option")
    options = {opt for _, func in learn._words_with_options() if func is not None for opt in _options_of(func)}
    summary = _section("## What simplydata handles", "### Can I trust it?", README)
    assert f"**{words} words (commands) in {len(learn.GROUPS)} groups, with {len(options)} different options" in summary
    assert re.search(rf"\d+ of the words compared in a public reliability study of {_study_cases()} cases", summary)


def test_handles_comes_before_the_philosophy():
    assert README.index("## What simplydata handles") < README.index("## Why simplydata exists")


def test_readme_starts_with_the_quick_start_and_links_the_full_lists():
    """A new user meets install and a quick start before the long parts; the long lists are one link away."""
    assert README.index("## Install") < README.index("## Quick start") < README.index("## Questions new users ask")
    assert README.index("## Quick start") < README.index("## What simplydata handles")
    assert f"(https://github.com/bioforkgithub/simplydata/blob/main/{HANDLES_PAGE})" in _section("## What simplydata handles", "### Can I trust it?", README)
    for heading in ("## How much simplydata reduces the problem", "## Packages underneath", "## By task",
                    "## Across the sciences", "## The lessons, one by one"):
        assert heading in HANDLES, heading
        assert not re.search(rf"^#+ {re.escape(heading.lstrip('# '))}$", README, flags=re.M), f"{heading} moved to {HANDLES_PAGE}"


def test_motto_is_the_same_everywhere():
    import simplydata

    assert f"**{MOTTO}**" in README.split("## ", 1)[0]
    tagline = "Easy to do, and you know why you're doing it."
    assert f"***{tagline}***" in README.split("## ", 1)[0]
    for script in ("make_manual.py", "make_30_days.py"):
        assert tagline in (ROOT / "docs" / script).read_text(encoding="utf-8"), script
    assert (simplydata.__doc__ or "").splitlines()[0] == MOTTO
    assert f'description = "{MOTTO}"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert MOTTO in (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert MOTTO in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    for script in ("make_manual.py", "make_dictionary.py", "make_30_days.py"):
        assert MOTTO in (ROOT / "docs" / script).read_text(encoding="utf-8"), script


def test_the_old_motto_is_gone():
    """The motto of before 2026-11-23 ("... to publication-ready statistics ...") is nowhere in the text files."""
    skip = {".git", "__pycache__", "build", "dist", ".pytest_cache"}
    found = []
    for path in ROOT.rglob("*"):
        if (path.suffix in {".md", ".py", ".toml", ".cff", ".tex", ".txt", ".yml", ".yaml", ".cfg", ".ipynb"}
                and not skip & set(path.relative_to(ROOT).parts) and path != Path(__file__).resolve()
                and path.is_file() and OLD_MOTTO in path.read_text(encoding="utf-8", errors="replace")):
            found.append(str(path.relative_to(ROOT)))
    assert not found, f"the old motto is still in: {found}"


def test_reduction_table_matches_the_code():
    import importlib.util

    spec = importlib.util.spec_from_file_location("count_reduction", ROOT / "validation" / "count_reduction.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    c = module.count()
    table = _section("## How much simplydata reduces the problem", "## Packages underneath")
    assert f"{c['lines'][1]} lines and {c['calls'][1]} function calls in the {c['tasks']} tasks" in table
    assert f"{c['lines'][0]} lines and {c['calls'][0]} calls" in table
    words = sum(1 for _, keys in learn.GROUPS for key in keys if learn._kind(key) != "option")
    options = {opt for _, func in learn._words_with_options() if func is not None for opt in _options_of(func)}
    assert f"{words + len(options)} names: {words} commands and {len(options)} options" in table


def test_words_compared_in_the_reliability_study_match_the_report():
    """The README says how many words the reliability study compares; count them in validation/report.md, so the
    claim stays true when either changes. A word is compared when its part 1 has a case for it or a row of its part 2
    table compares something; a word whose part 2 rows all say "none" (help, lessons, undo) is only run there."""
    words = [key for _, keys in learn.GROUPS for key in keys if learn._kind(key) != "option"]
    report = (ROOT / "validation" / "report.md").read_text(encoding="utf-8")
    part1 = report[report.index("## 1."):report.index("## 2.")]
    part2 = report[report.index("## 2."):report.index("## Choices")]
    compared_names = set(re.findall(r"^### `([^ `(]+)", part1, flags=re.M))
    run_names = set(compared_names)
    for line in part2.splitlines():
        if line.startswith("| `"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            word = cells[0].strip("`").split(" ")[0].split("(")[0]
            run_names.add(word)
            # a new spelling of "how" must not make a word count as compared by mistake
            assert cells[3] in {"table", "value", "result", "chart", "printed", "none"}, (word, cells[3])
            if cells[3] != "none":
                compared_names.add(word)
    compared = sum(1 for word in words if word in compared_names)
    run_only = sum(1 for word in words if word in run_names and word not in compared_names)
    assert run_only > 0 and "sdata.help" in run_names - compared_names  # the help word computes nothing to compare
    assert (f"compares {compared} of the\n{len(words)} words with the package underneath, and with R where R has the "
            f"method ({_study_cases()} cases)") in README
    assert f"{run_only} more words are run there\nbut give no number to compare" in README
    assert f"The other {len(words) - compared - run_only} words are not compared in the reliability study yet." in README
    assert (f"most words ({compared} of the {len(words)} so far) with that\n  package, with R where R has the method, "
            "and with published certified values") in README


def test_readme_links_work_on_pypi():
    """README.md is also the PyPI page, where a link relative to the repository leads nowhere (Manish 2026-12-13): every
    link is a full address or a heading of the README itself."""
    targets = (re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'(][^)]*)?\)", README)  # [x](url) and [x](url "title")
               + re.findall(r"^ {0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", README, flags=re.M)  # [x]: url
               + re.findall(r'(?:href|src)="([^"]+)"', README))
    relative = [t for t in targets if not t.startswith(("https://", "http://", "#"))]
    assert not relative, f"use the full https://github.com/bioforkgithub/simplydata/blob/main/... address: {relative}"


def test_the_readme_comparison_shows_the_tested_same_underneath_code():
    """The README's table of simplydata next to pandas or SciPy shows code from the manual's "same underneath"
    boxes, which the tests run and compare: each simplydata line comes from the entry's simplydata side and each
    package line from its library side (only the comment lines and the (1) marks are left out)."""
    from simplydata._underneath import UNDERNEATH

    table = README[README.index("<table>"):README.index("</table>")]
    blocks = [b.split("\n", 1)[1] for b in table.split("```python")[1:]]
    blocks = [b.split("```", 1)[0] for b in blocks]
    assert len(blocks) == 6
    entries = [e for e in UNDERNEATH.values() if not e.option]
    for ours, theirs in zip(blocks[::2], blocks[1::2]):
        first, ours = ours.strip().split("\n", 1)
        assert first == "import simplydata as sdata"  # each box runs when it is copied alone
        word = re.search(r"\.(\w+)\(", ours.strip().splitlines()[-1]).group(1)
        entry = next(e for e in entries if e.word == f"table.{word}" and
                     all(line.strip() in e.ours for line in ours.strip().splitlines()))
        library = "\n".join(entry.code.values())
        for line in theirs.strip().splitlines():
            assert line.strip() in library, (word, line)


def test_the_documents_are_one_click_from_the_top_of_the_readme():
    """Manish 2026-11-28: the manuals must be easy to find through links, without searching the folders."""
    top = README[:README.index("## Install")]
    assert "## Documents: everything in one click" in top
    for path in ("docs/manual/simplydata_30_days.pdf", "docs/manual/simplydata_manual.pdf",
                 "docs/manual/simplydataDictionary.pdf", "docs/simplydata_cheat_sheet.pdf",
                 "docs/what_simplydata_handles.md", "docs/how_simplydata_chooses.md", "validation/report.md"):
        if path.endswith(".pdf"):  # the PDFs open from GitHub Pages (the docs folder), so they open on phones too
            assert f"https://bioforkgithub.github.io/simplydata/{path[len('docs/'):]})" in top, path
        else:
            assert f"https://github.com/bioforkgithub/simplydata/blob/main/{path})" in top, path
        assert (ROOT / path).is_file(), path


def test_pdf_links_open_on_github_pages():
    """Every link to one of the PDFs (manual, dictionary, 30-day guide, cheat sheet) goes to GitHub Pages, not to the
    file's page on github.com (which shows no PDF on a phone): in the README, pyproject.toml, the package and the
    programs that write the documents."""
    import re

    old = re.compile(r"github\.com/bioforkgithub/simplydata/blob/[^\s)\"'}]*\.pdf")
    files = [ROOT / "README.md", ROOT / "pyproject.toml", *sorted((ROOT / "src").rglob("*.py")),
             *sorted((ROOT / "docs").glob("*.py"))]
    found = [f"{f.relative_to(ROOT)}: {m.group(0)}" for f in files for m in old.finditer(f.read_text(encoding="utf-8"))]
    assert not found, found
    from simplydata.learn_days import GUIDE_URL

    assert GUIDE_URL == "https://bioforkgithub.github.io/simplydata/manual/simplydata_30_days.pdf"
