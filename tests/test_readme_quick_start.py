"""The README's quick start runs, and prints exactly what the README says under "What it prints".

The README shows the printout of a light install (pip install simplydata, no R), so the test runs the code with R
switched off, in an empty folder (the code saves a chart and a table there).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def quick_start(readme: str) -> tuple[str, str]:
    """The code of the README's quick start and the printout written under it."""
    section = readme.split("## Quick start", 1)[1].split("\n## ", 1)[0]
    code = re.search(r"```python\n(.*?)```", section, re.S).group(1)
    printed = re.search(r"What it prints:\n\n```text\n(.*?)```", section, re.S).group(1)
    return code, printed


def test_the_readme_quick_start_prints_what_the_readme_says(tmp_path, monkeypatch, capsys):
    from simplydata import _r

    monkeypatch.setattr(_r, "_STATE", {"error": "no R", "missing": "rpy2"})
    monkeypatch.chdir(tmp_path)
    code, printed = quick_start((ROOT / "README.md").read_text(encoding="utf-8"))
    exec(compile(code, "README quick start", "exec"), {})
    out = capsys.readouterr().out
    assert out == printed, ("The README quick start prints something else now: paste this under 'What it prints' "
                            "in README.md:\n" + out)
    assert (tmp_path / "maths_marks.png").is_file() and (tmp_path / "maths_marks.xlsx").is_file()
