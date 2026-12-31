"""Write the generated numbers of README.md, validation/README.md and docs/what_simplydata_handles.md from the code,
the cases of the study, validation/report.md and count_reduction.py.

    python validation/update_readme_counts.py           # update the files
    python validation/update_readme_counts.py --check   # exit 1 when one is out of date

The numbers it writes are the ones tests/test_readme_handles.py compares (test_summary_counts_match_the_code,
test_reduction_table_matches_the_code, test_words_compared_in_the_reliability_study_match_the_report): the words,
groups and options, the cases of the reliability study and the words it compares (from validation/report.md, so
run validation/make_report.py first), and the lines and calls of the "same underneath" tasks. The GitHub workflow rebuild-docs.yml runs it after rebuilding the report. Everything else in these files is
written by hand.
"""

from __future__ import annotations

import importlib.util
import inspect
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
HANDLES = ROOT / "docs" / "what_simplydata_handles.md"
STUDY = ROOT / "validation" / "README.md"
FILES = [README, HANDLES, STUDY]
sys.path.insert(0, str(ROOT / "src"))

from simplydata import learn  # noqa: E402


def _options_of(func) -> list[str]:
    """The options of one word: its parameters with a default (the same rule as the README test)."""
    out = []
    for p in inspect.signature(func).parameters.values():
        if p.name == "self" or p.kind is p.VAR_KEYWORD or (p.kind is p.VAR_POSITIONAL and p.name == "extra"):
            continue
        if p.kind is not p.VAR_POSITIONAL and p.default is not p.empty:
            out.append(p.name)
    return out


# the kinds of comparison of part 2 of the report ("how"); "none" compares nothing
HOW = {"table", "value", "result", "chart", "printed", "none"}


def compared_words(report: str) -> tuple[int, int]:
    """(words the study compares, words it only runs), as the README test counts them.

    A word is compared when part 1 of the report has a case for it, or a row of part 2 (the same underneath) for it
    compares something; a word whose part 2 rows all say "none" (help, lessons, undo: no number to compare) is only
    run.
    """
    part1 = report[report.index("## 1."):report.index("## 2.")]
    part2 = report[report.index("## 2."):report.index("## Choices")]
    compared = set(re.findall(r"^### `([^ `(]+)", part1, flags=re.M))
    run = set(compared)
    for line in part2.splitlines():
        if line.startswith("| `"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            word = cells[0].strip("`").split(" ")[0].split("(")[0]
            run.add(word)
            if cells[3] not in HOW:
                raise SystemExit(f"validation/report.md part 2: unknown kind of comparison {cells[3]!r} for {word}; "
                                 "add it to HOW in this script and in tests/test_readme_handles.py")
            if cells[3] != "none":
                compared.add(word)
    words = [key for _, keys in learn.GROUPS for key in keys if learn._kind(key) != "option"]
    return sum(1 for w in words if w in compared), sum(1 for w in words if w in run and w not in compared)


def _module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "validation" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses look the module up while it loads
    spec.loader.exec_module(module)
    return module


def study_counts() -> dict:
    """The cases of the study by kind, its datasets, and the words (and words with options) that have a case."""
    cases = _module("cases").CASES
    kinds = [case.kind for case in cases]
    return {"cases": len(cases), "datasets": len({case.dataset for case in cases} - {"made-up"}),
            "case_words": len({case.word for case in cases}),
            "case_options": len({(case.word, case.option) for case in cases}),
            "no_data": sum(1 for case in cases if case.dataset == "checks against R (no published example)"),
            **{kind: kinds.count(kind) for kind in ("published", "real data", "made-up", "closed form")}}


def counts() -> dict:
    words = sum(1 for _, keys in learn.GROUPS for key in keys if learn._kind(key) != "option")
    options = {opt for _, func in learn._words_with_options() if func is not None for opt in _options_of(func)}
    report = (ROOT / "validation" / "report.md").read_text(encoding="utf-8")
    compared, run_only = compared_words(report)
    from simplydata._underneath import UNDERNEATH

    boxes = {key.split(" ")[0] for key in UNDERNEATH} & {key for _, keys in learn.GROUPS for key in keys
                                                          if learn._kind(key) != "option"}
    return {"words": words, "groups": len(learn.GROUPS), "options": len(options), "compared": compared,
            "run_only": run_only, "boxes": len(boxes), "entries": len(UNDERNEATH),
            "no_table": sum(1 for entry in UNDERNEATH.values() if not getattr(entry, "data", None)), **study_counts(),
            "reduction": _module("count_reduction").count()}


def update(texts: dict, c: dict) -> dict:
    r = c["reduction"]
    (ours_lines, lib_lines), (ours_calls, lib_calls) = r["lines"], r["calls"]
    ours_median, lib_median = r["median lines"]
    fewer = round(100 * (1 - ours_lines / lib_lines))
    swaps = [
        (r"\*\*\d+ words \(commands\) in \d+ groups, with \d+ different options",
         f"**{c['words']} words (commands) in {c['groups']} groups, with {c['options']} different options"),
        (r"\d+ of the words compared in a public reliability study of \d+ cases",
         f"{c['compared']} of the words compared in a public reliability study of {c['cases']} cases"),
        (r"\(\d+ of the \d+ are made-up: edge cases", f"({c['made-up']} of the {c['cases']} are made-up: edge cases"),
        (r"\d+ names: \d+ commands and \d+ options",
         f"{c['words'] + c['options']} names: {c['words']} commands and {c['options']} options"),
        (r"\d+ lines and \d+ function calls in the \d+ tasks",
         f"{lib_lines} lines and {lib_calls} function calls in the {r['tasks']} tasks"),
        (r"\(median [\d.]+ lines a task\); this library code",
         f"(median {lib_median:g} lines a task); this library code"),
        (r"\d+ lines and \d+ calls \(median [\d.]+ lines a task\), about \d+ % fewer lines",
         f"{ours_lines} lines and {ours_calls} calls (median {ours_median:g} lines a task), about {fewer} % fewer lines"),
        (r"compares \d+ of the\n\d+ words with the package underneath, and with R where R has the method \(\d+ cases\)",
         f"compares {c['compared']} of the\n{c['words']} words with the package underneath, and with R where R has the "
         f"method ({c['cases']} cases)"),
        (r"\d+ more words are run there\nbut give no number to compare", f"{c['run_only']} more words are run there\nbut give no number to compare"),
        (r"The other \d+ words are not compared in the reliability study yet",
         f"The other {c['words'] - c['compared'] - c['run_only']} words are not compared in the reliability study yet"),
        (r"most words \(\d+ of the \d+ so far\) with that\n  package, with R where R has the method, and with published",
         f"most words ({c['compared']} of the {c['words']} so far) with that\n  package, with R where R has the method, "
         "and with published"),
        # validation/README.md
        (r"\d+ of the \d+ cases, each labelled", f"{c['made-up']} of the {c['cases']} cases, each labelled"),
        (r"\d+ of the \d+ run on made-up\n   practice tables \(all practice tables are made up; \d+ need no table\)",
         f"{c['entries'] - c['no_table']} of the {c['entries']} run on made-up\n   practice tables (all practice tables "
         f"are made up; {c['no_table']} need no table)"),
        (r"For \d+ of simplydata's \d+ words \(\d+ entries,",
         f"For {c['boxes']} of simplydata's {c['words']} words ({c['entries']} entries,"),
        (r"The study now has \d+ cases on \d+ datasets: \d+ with a published or certified answer, \d+ compared with the\n"
         r"parent package and R, \d+ made-up cases and \d+ closed-form checks",
         f"The study now has {c['cases']} cases on {c['datasets']} datasets: {c['published']} with a published or "
         f"certified answer, {c['real data']} compared with the\nparent package and R, {c['made-up']} made-up cases and "
         f"{c['closed form']} closed-form checks"),
        (r"\d+ of the \d+ are simulation and formula checks against R that use no data at\nall; the other \d+ run on real data",
         f"{c['no_data']} of the {c['real data']} are simulation and formula checks against R that use no data at\n"
         f"all; the other {c['real data'] - c['no_data']} run on real data"),
        (r"They cover \d+ words, or \d+ words and options",
         f"They cover {c['case_words']} words, or {c['case_options']} words and options"),
        (r"simplydata has \d+ words \(and 2 options listed as words, `show=` and `error=`\)\. Of the \d+:",
         f"simplydata has {c['words']} words (and 2 options listed as words, `show=` and `error=`). Of the {c['words']}:"),
        (r"\*\*\d+ are compared with a reference here\*\*", f"**{c['compared']} are compared with a reference here**"),
        (r"\*\*\d+ are run but have nothing to compare\*\*", f"**{c['run_only']} are run but have nothing to compare**"),
        (r"\*\*\d+ are not compared yet\*\*", f"**{c['words'] - c['compared'] - c['run_only']} are not compared yet**"),
    ]
    for pattern, new in swaps:
        found = 0
        for path in texts:
            texts[path], n = re.subn(pattern, lambda _m, new=new: new, texts[path])
            found += n
        if found != 1:
            raise SystemExit(f"README.md, validation/README.md and {HANDLES.name}: expected one match of {pattern!r}, found {found}; "
                             "update this script")
    return texts


def main(argv: list[str]) -> int:
    old = {path: path.read_text(encoding="utf-8") for path in FILES}
    new = update(dict(old), counts())
    if "--check" in argv:
        print("up to date" if new == old else "the counts are out of date: run python validation/update_readme_counts.py")
        return 0 if new == old else 1
    changed = [path for path in FILES if new[path] != old[path]]
    for path in changed:
        path.write_text(new[path], encoding="utf-8", newline="\n")
        print(f"Updated the counts in {path.relative_to(ROOT).as_posix()}")
    if not changed:
        print("The counts are up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
