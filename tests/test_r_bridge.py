"""The bridge to R (simplydata._r): starting, messages, warnings and conversions."""

import numpy as np
import pytest

from simplydata import SimplydataError, _r
from simplydata._r import RMissing, _version_key, r_call


# ---------------------------------------------------------------- without R
def test_newest_r_folder_is_chosen_by_number():
    folders = [r"C:\Program Files\R\R-4.9.3", r"C:\Program Files\R\R-4.10.0", r"C:\Program Files\R\R-4.2.1"]
    assert max(folders, key=_version_key).endswith("R-4.10.0")


def test_on_windows_the_r_of_this_conda_environment_comes_before_program_files(monkeypatch, tmp_path):
    # the full install (environment-full.yml): R and its packages are in the conda environment (Lib/R); an older R
    # under Program Files, without those packages, must not be chosen in its place
    own = tmp_path / "env" / "Lib" / "R"
    (own / "bin" / "x64").mkdir(parents=True)
    (tmp_path / "Program Files" / "R" / "R-4.6.0" / "bin").mkdir(parents=True)
    monkeypatch.setattr(_r.sys, "platform", "win32")
    monkeypatch.setattr(_r.sys, "prefix", str(tmp_path / "env"))
    monkeypatch.setenv("ProgramFiles", str(tmp_path / "Program Files"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("R_HOME", raising=False)
    _r._windows_paths()
    assert _r.os.environ["R_HOME"] == str(own)
    assert _r.os.environ["PATH"].startswith(str(own / "bin" / "x64"))


def test_r_that_did_not_start_says_why_in_plain_words(monkeypatch, tmp_path):
    # rpy2's own error ("list index out of range") is never shown: the message says what to do instead
    monkeypatch.setattr(_r, "_STATE", {"error": "list index out of range", "missing": "R"})
    (tmp_path / "bin").mkdir()
    monkeypatch.setenv("R_HOME", str(tmp_path))
    with pytest.raises(RMissing) as error:
        _r.need_r(("vegan",), "NMDS")
    text = str(error.value)
    assert "list index out of range" not in text
    assert f"R is installed (in {tmp_path}) but did not start from Python" in text
    assert "R_HOME" in text and 'install.packages(c("vegan"))' in text


def test_r_home_without_r_says_so(monkeypatch, tmp_path):
    monkeypatch.setattr(_r, "_STATE", {"error": "list index out of range", "missing": "R"})
    monkeypatch.setenv("R_HOME", str(tmp_path / "nothing here"))
    with pytest.raises(RMissing, match="R_HOME is set to .*but that folder has no R in it") as error:
        _r.need_r(("vegan",), "NMDS")
    assert "list index out of range" not in str(error.value)


def test_r_not_found_says_install_r(monkeypatch):
    monkeypatch.setattr(_r, "_STATE", {"error": "list index out of range", "missing": "R"})
    monkeypatch.delenv("R_HOME", raising=False)
    monkeypatch.setattr("shutil.which", lambda name: None)
    with pytest.raises(RMissing, match="R was not found on this computer: install R from https://cran.r-project.org"):
        _r.need_r(("vegan",), "NMDS")


def test_missing_rpy2_says_restart(monkeypatch):
    monkeypatch.setattr(_r, "_STATE", {"error": "No module named 'rpy2'", "missing": "rpy2"})
    with pytest.raises(RMissing, match=r'pip install "simplydata\[r\]".*then restart Python'):
        _r.need_r(("vegan",), "NMDS")


# ---------------------------------------------------------------- with R
def test_messages_are_silent_and_warnings_become_notes(needs_r, capsys):
    assert r_call("message('hello from R'); print('printed'); 1")[0] == 1
    assert capsys.readouterr().out == ""
    assert r_call("warning('test warning'); 2", source="test")[0] == 2
    assert capsys.readouterr().out == "Note from R (test): test warning.\n"


def test_missing_values_go_to_r_as_na(needs_r):
    assert r_call("sum(is.na(x))", x=[1.0, None, 3.0])[0] == 1
    assert r_call("sum(is.na(x))", x=np.array([1.0, np.nan]))[0] == 1
    assert r_call("sum(is.na(x))", x=np.array(["a", None, "c"], dtype=object))[0] == 1
    assert r_call("is.logical(x) && sum(is.na(x)) == 1", x=np.array([True, None], dtype=object))[0]


def test_values_come_back_from_r(needs_r):
    assert r_call("NULL") is None
    assert r_call("factor(c('b', 'a', NA))").tolist() == ["b", "a", None]
    assert r_call("list(a = 1, b = 'x')")["b"].tolist() == ["x"]
    assert r_call("matrix(1:6, nrow = 2)").shape == (2, 3)


def test_values_from_r_own_their_memory(needs_r):
    """A result must not be a view into R's memory: once R collects the vector and reuses that memory, a view
    silently fills with other data (seen on CI as a test whose x turned into one repeated number)."""
    got = r_call("list(x = as.numeric(1:108) / 7, n = 1:5, m = matrix(as.numeric(1:6), nrow = 2))")
    x, n, m = got["x"], got["n"], got["m"]
    want_x, want_n, want_m = x.copy(), n.copy(), m.copy()
    del got
    for _ in range(5):
        r_call("invisible(lapply(1:2000, function(i) rnorm(108))); invisible(gc())")
    for array in (x, n, m):
        owner = array if array.base is None else array.base
        assert isinstance(owner, np.ndarray) and owner.flags.owndata, "an R result still points into R's memory"
    assert np.array_equal(x, want_x) and np.array_equal(n, want_n) and np.array_equal(m, want_m)


def test_too_big_whole_numbers_are_refused(needs_r):
    with pytest.raises(SimplydataError, match="too big to pass to R exactly"):
        r_call("x", x=np.array([2 ** 60], dtype=np.int64))


def test_every_r_package_is_listed_and_installed_in_ci():
    """Each R package a word asks for (r_call(packages=...)) is in conftest.R_PACKAGES, which the needs_r
    fixture checks, and in the CI step that installs R packages."""
    import pathlib
    import re

    from conftest import R_PACKAGES, R_PACKAGES_HEAVY

    R_PACKAGES = R_PACKAGES + R_PACKAGES_HEAVY  # noqa: N806 - the heavy ones are installed in their own CI step
    root = pathlib.Path(__file__).resolve().parents[1]
    used = set()
    for path in (root / "src" / "simplydata").rglob("*.py"):
        for group in re.findall(r"packages=\(([^)]*)\)", path.read_text(encoding="utf-8")):
            used.update(re.findall(r'"([A-Za-z0-9.]+)"', group))
    assert used <= set(R_PACKAGES), f"add to R_PACKAGES in tests/conftest.py: {sorted(used - set(R_PACKAGES))}"
    workflow = (root / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    missing = [p for p in R_PACKAGES if f'"{p}"' not in workflow]
    assert not missing, f"install these R packages in .github/workflows/tests.yml: {missing}"


def test_the_bayesian_packages_come_from_one_build_on_linux_ci():
    """Stan's draws for one seed depend on rstanarm's build, so the Linux test jobs and the docs rebuild (which
    writes the outputs those jobs compare) install every heavy package from the same dated snapshot."""
    import pathlib
    import re

    from conftest import R_PACKAGES_HEAVY

    root = pathlib.Path(__file__).resolve().parents[1]
    script = (root / ".github" / "actions" / "setup-simplydata" / "pin_bayesian_packages.R").read_text(encoding="utf-8")
    assert re.search(r'^SNAPSHOT <- "\d{4}-\d{2}-\d{2}"$', script, re.M), "pin_bayesian_packages.R names no snapshot day"
    pinned = re.search(r"^PINNED <- c\(([^)]*)\)$", script, re.M)
    assert pinned, "pin_bayesian_packages.R names no packages"
    missing = [p for p in R_PACKAGES_HEAVY if f'"{p}"' not in pinned.group(1)]
    assert not missing, f"pin these in pin_bayesian_packages.R: {missing}"
    workflow = (root / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    action = (root / ".github" / "actions" / "setup-simplydata" / "action.yml").read_text(encoding="utf-8")
    assert ".github/actions/setup-simplydata/pin_bayesian_packages.R" in workflow, "tests.yml does not pin them"
    assert "pin_bayesian_packages.R" in action, "the docs rebuild (setup-simplydata) does not pin them"
