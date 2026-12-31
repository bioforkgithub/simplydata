"""What a newcomer, a reviewer or a security officer reads first is true: the front pages, the licences, the list of
files with data in temporary places, the release workflow, and the answers to a bad web address."""

import ast
import itertools
import re
import tempfile
import urllib.request
from pathlib import Path

import pytest

import simplydata as sdata

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "simplydata"


def _text(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def _one_line(text: str) -> str:
    return " ".join(text.split())


# ---------------------------------------------------------------- files in temporary places
# (file, the tempfile function it calls) -> what SECURITY.md must say about it
TEMPORARY = {("_data.py", "TemporaryDirectory"): "An SPSS file read from a web address",
             ("_web.py", "mkstemp"): "simplydata_chart_....html"}


def test_security_names_every_temporary_file_the_source_makes():
    makers = {"mkstemp", "mkdtemp", "TemporaryDirectory", "NamedTemporaryFile", "TemporaryFile",
              "SpooledTemporaryFile", "gettempdir"}
    found = set()
    for path in SOURCE.rglob("*.py"):
        if "_underneath" in path.parts:  # the manual's boxes: code shown and tested, not run by a word
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call):
                called = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                if called in makers:
                    found.add((path.relative_to(SOURCE).as_posix(), called))
    assert found == set(TEMPORARY), "name each temporary file with data in SECURITY.md and README, then here"
    security = _one_line(_text("SECURITY.md"))
    for words in TEMPORARY.values():
        assert words in security


def test_the_privacy_pages_name_the_temporary_files_of_the_packages_underneath():
    security, readme = _one_line(_text("SECURITY.md")), _one_line(_text("README.md"))
    for words in ("openpyxl", "`.simplydata-`", "DuckDB", "R keeps a session folder",
                  "simplydata does not delete this file"):
        assert words in security
    for words in ("does not delete it", "`.simplydata-...`", "while an Excel file is saved",
                  "an SPSS file read from a web address", "SQL query too big for the memory", "R's own session folder"):
        assert words in readme
    assert "The one exception holds no data" not in security
    assert "Temporary files are deleted at once" not in readme


def test_saving_an_excel_file_leaves_nothing_in_the_temporary_folder(tmp_path, monkeypatch):
    folder = tmp_path / "temporary"
    folder.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    sdata.get_example("marks").save(tmp_path / "marks.xlsx")
    assert (tmp_path / "marks.xlsx").is_file()
    assert list(folder.iterdir()) == []


# ---------------------------------------------------------------- the front pages
def _documents(text: str) -> list:
    lines = text[text.index("| Document | What you find there |"):].splitlines()
    return list(itertools.takewhile(lambda line: line.startswith("|"), lines))


def test_the_first_page_of_the_website_lists_the_documents_of_the_readme():
    assert _documents(_text("docs/index.md")) == _documents(_text("README.md"))
    assert len(_documents(_text("README.md"))) > 10


def test_no_page_of_the_website_links_to_a_file_outside_it():
    """GitHub Pages serves docs/ only: ../README.md is a page that is not there."""
    for path in (ROOT / "docs").glob("*.md"):
        assert "](../" not in path.read_text(encoding="utf-8"), path.name


def test_the_readme_names_the_tested_python_versions():
    tested = re.search(r"""python-version: .*?'(\["3\.\d+"(?:, "3\.\d+")+\])'""", _text(".github/workflows/tests.yml"))
    versions = re.findall(r"3\.\d+", tested.group(1))
    said = ", ".join(versions[:-1])
    readme = _text("README.md")
    assert f"| Python {said} or {versions[-1]} (the tested versions" in readme
    assert f"{said} and {versions[-1]} are tested" in readme
    assert re.findall(r"Python :: (3\.\d+)", _text("pyproject.toml")) == versions


def test_the_readme_cites_the_author_of_the_citation_file():
    family = re.search(r"family-names: (\w+)", _text("CITATION.cff")).group(1)
    readme = _text("README.md")
    cited = readme[readme.index("## How to cite"):readme.index("## Licence")]
    assert f"> {family}, " in cited


def test_every_simplydata_box_of_the_comparison_table_runs_alone(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    readme = _text("README.md")
    rows = readme[readme.index("<tr><th>simplydata</th>"):readme.index("</table>")]
    boxes = [code for code in re.findall(r"```python\n(.*?)```", rows, re.S) if "sdata." in code]
    assert len(boxes) == 3
    for code in boxes:
        exec(compile(code, "README.md", "exec"), {})  # noqa: S102 - the README's own code


# ---------------------------------------------------------------- licences
def test_the_licence_file_is_the_mit_text_alone():
    """One more sentence, and GitHub no longer knows that it is the MIT licence."""
    assert _text("LICENSE").startswith("MIT License\n")
    assert _text("LICENSE").rstrip().endswith("OTHER DEALINGS IN THE\nSOFTWARE.")


def test_every_stored_data_file_is_in_the_list_of_licences():
    listed = _text("DATA_LICENSES.md").replace("Wampler1 to Wampler5", " ".join(f"Wampler{i}" for i in range(1, 6)))
    files = [path for folder in ("validation/data", "tests/data", "src/simplydata/data")
             for path in (ROOT / folder).rglob("*") if path.is_file() and path.suffix not in (".py", ".pyc")]
    assert len(files) > 50
    missing = [path.name for path in files if not re.search(rf"\b{re.escape(path.stem)}\b", listed)]
    assert not missing


# ---------------------------------------------------------------- maintenance and release
def test_the_range_in_maintaining_is_the_real_one():
    real = re.search(r'"(pandas>=[^"]+)"', _text("pyproject.toml")).group(1)
    assert set(re.findall(r"pandas>=[\d.]+,<4", _text("MAINTAINING.md"))) == {real}


def test_a_release_stops_when_its_tag_is_not_the_version():
    publish = _text(".github/workflows/publish.yml")
    assert publish.index('[ "$TAG" != "v$version" ]') < publish.index("python -m build")
    pattern = re.search(r"sed -n 's/(.*?)/\\1/p' (\S+)\)", publish)
    found = re.findall(pattern.group(1).replace(r"\(", "(").replace(r"\)", ")"), _text(pattern.group(2)), re.M)
    assert found == [sdata.__version__]
    assert re.search(r"gh-action-pypi-publish@[0-9a-f]{40}\b", publish)


def test_no_workflow_writes_a_branch_name_into_a_shell_line():
    """${{ github.head_ref }} and the like are text of whoever opens the pull request: they go through env."""
    for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\$\{\{[^}]*(?:head_ref|inputs\.|github\.event\.)", line):
                assert re.match(r"\s*(?:- )?(?!run:)[\w-]+: ", line), f"{path.name}:{number}: {line.strip()}"


# ---------------------------------------------------------------- web addresses and damaged files
@pytest.mark.parametrize("address, advice", [
    ("https://user:secret@example.org/x.csv", "a user name or a password"),
    ("https://user:sec/ret@example.org/x.csv", "a user name or a password"),
    ("https://user@example.org/x.csv", "a user name or a password"),
    ("https://example.org/my file.csv", "%20"),
    ("http://[bad/x.csv", "typing mistake"),
    ("https://example.org:port/x.csv", "typing mistake"),
])
def test_a_bad_web_address_gets_plain_advice_and_no_password_is_printed(address, advice, capsys):
    with pytest.raises(sdata.SimplydataError) as stop:
        sdata.table(address)
    said = str(stop.value) + capsys.readouterr().out
    assert advice in said and 'sdata.table("data.csv")' in said
    assert "secret" not in said and "ret@" not in said and "sec/" not in said


def test_an_address_sent_on_never_shows_its_password():
    from simplydata._data import _SafeRedirect

    asked = urllib.request.Request("https://example.org/x.csv")  # made here, never sent
    with pytest.raises(sdata.SimplydataError) as stop:
        _SafeRedirect().redirect_request(asked, None, 302, "", {}, "ftp://user:secret@example.org/x.csv")
    assert "secret" not in str(stop.value)


def test_an_at_sign_later_in_an_address_is_no_password():
    from simplydata._data import _check_web_address

    _check_web_address("https://example.org/@team/x.csv?to=a@b.org")
    _check_web_address("https://example.org:8080/x.csv")


def test_a_damaged_xml_file_gets_plain_advice(tmp_path):
    (tmp_path / "damaged.xml").write_text("<r><row><a>1</a></row>", encoding="utf-8")
    with pytest.raises(sdata.SimplydataError, match='"damaged.xml" is not a complete XML file'):
        sdata.table(tmp_path / "damaged.xml")


def test_every_install_line_with_an_extra_has_quotes():
    """zsh, the usual shell of a Mac, reads [files] without quotes as a pattern of file names."""
    found = [f"{path.name}:{number}" for path in SOURCE.rglob("*.py")
             for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
             if "pip install simplydata[" in line]
    assert not found
