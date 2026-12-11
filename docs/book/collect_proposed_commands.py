"""Gather the filled-in "# proposed_command:" lines of the book's private review copies into one dated table.

The review copies are written by  python docs/make_book.py --review FOLDER : every step of every program, with an
empty "# proposed_command:" line under it. The owner writes a better word after the colon. This script reads every
review copy in FOLDER and writes FOLDER/proposed_commands_<date>.md, a Markdown table with one row for each filled
line: the word the step teaches, the program, the step, the simplydata line(s) the step has now, and the proposal.

It only collects. It renames nothing: each proposal then goes through the naming method before anything changes.

    python docs/book/collect_proposed_commands.py FOLDER [--date YYYY-MM-DD]
"""

from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import plan  # noqa: E402
import steps  # noqa: E402

_STEP = re.compile(r"^# ---- Step (\d+): (.*)$")
_PROPOSED = "# proposed_command:"


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", "<br>")


def read_review_copy(path: Path, chapter: plan.Chapter, program: plan.Program) -> list[dict]:
    """The filled proposals of one review copy, each with its word, step and current lines."""
    has_setup = steps.PROGRAMS.get(f"{chapter.folder}/{program.file}", steps.ProgramText("", None, "")).setup
    found, number, title, code = [], 0, "", []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = _STEP.match(line)
        if match:
            number, title, code = int(match.group(1)), match.group(2), []
        elif line.startswith(_PROPOSED):
            proposal = line[len(_PROPOSED):].strip()
            if proposal and number:
                index = number - (2 if has_setup else 1)
                word = program.items[index] if 0 <= index < len(program.items) else "(reading the practice table)"
                found.append({"word": word, "program": f"{chapter.folder}/{program.file}.py",
                              "step": f"{number}: {title}", "now": "\n".join(code), "proposal": proposal})
        elif number and line and not line.startswith("#"):
            code.append(line)
    return found


def collect(folder: Path) -> list[dict]:
    rows = []
    for chapter in plan.CHAPTERS:
        for program in chapter.programs:
            path = folder / chapter.folder / f"{program.file}_review.py"
            if path.exists():
                rows += read_review_copy(path, chapter, program)
    return rows


def write_table(rows: list[dict], target: Path, date: str) -> None:
    lines = [f"# Proposed commands from the review copies of the book ({date})", "",
             f"{len(rows)} filled `# proposed_command:` line(s). Nothing has been renamed: each proposal goes through "
             "the naming method first.", "",
             "| Word | Program | Step | Lines now | Proposal |", "|---|---|---|---|---|"]
    lines += [f"| `{_cell(r['word'])}` | {_cell(r['program'])} | {_cell(r['step'])} | `{_cell(r['now'])}` | "
              f"{_cell(r['proposal'])} |" for r in rows]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str]) -> None:
    if not argv or argv[0].startswith("--"):
        raise SystemExit("Give the folder of the review copies: collect_proposed_commands.py FOLDER")
    folder = Path(argv[0])
    date = argv[argv.index("--date") + 1] if "--date" in argv else datetime.date.today().isoformat()
    rows = collect(folder)
    target = folder / f"proposed_commands_{date}.md"
    write_table(rows, target, date)
    print(f"{len(rows)} proposal(s) written to {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
