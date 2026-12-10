"""The full install (environment-full.yml and its one R line) holds every R package CI installs, and README.md and
the manual give the same R line; the weekly .github/workflows/full-install.yml makes the environment on three
systems."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENV = (ROOT / "environment-full.yml").read_text(encoding="utf-8")
R_LINE = re.search(r'^#   (Rscript -e ".*install\.packages.*")$', ENV, re.MULTILINE).group(1)


def test_every_r_package_ci_installs_is_in_the_full_install():
    from conftest import R_PACKAGES, R_PACKAGES_HEAVY

    conda = set(re.findall(r"^  - ([a-z0-9.\-]+)", ENV, re.MULTILINE))
    by_r = set(re.findall(r"'([A-Za-z0-9.]+)'", R_LINE.split("setdiff(c(")[1].split("), rownames")[0]))
    missing = [p for p in (*R_PACKAGES, *R_PACKAGES_HEAVY)
               if f"r-{p.lower()}" not in conda and f"bioconductor-{p.lower()}" not in conda and p not in by_r]
    assert not missing, f"add to environment-full.yml (as r-<name>) or to its R line: {missing}"
    both = sorted(p for p in by_r if f"r-{p.lower()}" in conda)
    assert not both, f"in environment-full.yml twice (conda and the R line): {both}"


def test_readme_gives_the_same_r_line_and_every_extra():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert R_LINE in readme
    assert R_LINE in (ROOT / "docs" / "make_manual.py").read_text(encoding="utf-8")  # the manual's install page
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    extras = pyproject.split("[project.optional-dependencies]")[1].split("\n[")[0]
    real = {name for name, value in re.findall(r"^([a-z]+) = \[(.*?)\]", extras, re.MULTILINE | re.DOTALL)
            if value.strip() and name != "test"}
    asked = set(re.search(r"- simplydata\[([a-z,]+)\]", ENV).group(1).split(","))
    assert asked == real
