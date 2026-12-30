"""What the entries of simplydata._method_basis claim, against the code and the reliability study.

The final check of 2026-12-30 found entries that named an option that stops with an error, a memory limit said to be
the same on every computer, "R and MATLAB give the same" where nothing was compared, and an entry that described two
other methods instead of the default.
"""

from __future__ import annotations

import inspect
import re
from pathlib import Path

import pytest

from simplydata import SimplydataError, learn
from simplydata import _memory_guard as guard
from simplydata._method_basis import BASIS

ROOT = Path(__file__).resolve().parents[1]
GB = 10 ** 9


# options of the parent packages, of functions inside a text, and of a word that takes the names of a distribution
OF_OTHERS = {
    'table.compare_balanced_groups_of test_method="matching"': {"caliper"},  # R MatchIt
    "table.make_one_table_for_each_group_in": {"for_each_group_in"},  # "on most words"
    "f.find_value_at": {"x"},  # the letter of the formula
    'grid.find_fact name="characteristic polynomial"': {"x"},
    "f.find_limit_as": {"dir"},  # SymPy
    "grid.change_size_to": {"order"},  # SciPy zoom
    "table.check_if_sorted_by": {"descending"},  # Polars
    "table.add_column add_working_days() count_working_days()": {"skipping_dates", "holidays"},  # "inside either function"
    'sdata.make_run_of_dates every="working day"': {"holidays"},  # NumPy
    "sdata.distribution": {"mean", "sd", "size", "prob"},  # each distribution has its own names
    'sdata.distribution "studentized range"': {"k", "df"},
    'sdata.distribution "multivariate normal"': {"mean", "cov"},
    'sdata.distribution "mixture"': {"of", "shares"},
    'sdata.distribution "from values"': {"chances"},
    'sdata.distribution "histogram"': {"counts", "bin_edges"},
    "curve.find_value_at": {"in_order"},  # sdata.fit_curve_through
    "curve.show_knots": {"slopes"},
    'table.add_rolling_column weights="exponential"': {"adjust"},  # pandas and Polars
    "table.add_rolling_column start_from_first_value=": {"adjust"},
}


# the chart words (their keys have no dot) are read by tests/test_chart_texts.py
NOT_CHARTS = [k for k in BASIS if "." in k.partition(" ")[0]]


def _options(key: str) -> set[str]:
    """The option names in the signature of a word (none for a word that is not there)."""
    word = learn._function(key) if key in set(learn._all_keys()) else None
    return set(inspect.signature(word).parameters) if word is not None else set()


def _words_named_in(text: str) -> list[str]:
    """The words an entry sends the reader to, such as show(), as_pandas() or table.find_percentile_of(...)."""
    names = set(re.findall(r"\b([a-z_0-9]+)\(", text)) | set(re.findall(r"\.([a-z_0-9]+)", text)) | set(
        re.findall(r"\b([a-z0-9]+(?:_[a-z0-9]+)+)\b(?!=)", text))
    return [key for key in learn._all_keys() if key.rsplit(".", 1)[-1] in names]


@pytest.mark.parametrize("key", NOT_CHARTS)
def test_every_option_named_as_an_alternative_exists(key):
    """grid.show_first_rows() told the reader to use rows=, an old name that stops with an error."""
    text = BASIS[key].alternatives
    known = _options(key.partition(" ")[0]) | OF_OTHERS.get(key, set())
    for other in _words_named_in(text):
        known |= _options(other)
    plain = re.sub(r'"[^"]*"', '""', text)  # a formula such as "y = a * x" names no option
    wrong = [name for name in re.findall(r"(?<![\w.])([a-z][a-z_0-9]*)=(?!=)", plain) if name not in known]
    assert not wrong, f"{key!r}: the alternatives name {wrong}, which no word named there has: {text}"


def test_no_entry_says_that_the_memory_limit_is_the_same_on_every_computer():
    for key, b in BASIS.items():
        text = " ".join((b.default, b.alternatives, b.why, b.checks))
        if "GB" in text:
            assert "same on every computer" not in text and "never depends on the machine" not in text, key


def test_with_little_free_memory_the_limit_is_below_2_gb(monkeypatch):
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: 5 * GB)
    guard.need_memory("add_clusters", 1.8 * GB, "a distance for each pair", "Use fewer rows.")
    monkeypatch.setattr(guard, "_ask_free_memory", lambda: 3 * GB)
    with pytest.raises(SimplydataError, match="more than half of the memory"):
        guard.need_memory("add_clusters", 1.8 * GB, "a distance for each pair", "Use fewer rows.")


def _compared_with(program: str) -> set[str]:
    """The words and options of the reliability report with a row that compares them with this program."""
    found, key = set(), ""
    for line in (ROOT / "validation" / "report.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("### `"):
            key = line[5:].rstrip("`")
        cells = line.split("|")
        if len(cells) > 6 and re.match(rf"\s*{program}\b", cells[2]) and cells[6].strip().startswith("pass"):
            found.add(key)
    return found


@pytest.mark.parametrize("program", ["R", "MATLAB"])
def test_numbers_agree_with_another_program_only_where_the_study_compares_them(program):
    """21 entries said "the numbers agree with SciPy (and with R and MATLAB, which call the same routines)"."""
    compared, wrong = _compared_with(program), []
    for key, b in BASIS.items():
        for claim in re.findall(r"numbers agree with [^.;]*", b.why):
            if re.search(rf"\b{program}\b", claim) and key not in compared:
                wrong.append((key, claim))
    assert not wrong, f"the reliability study has no {program} row for: {wrong}"


@pytest.mark.parametrize("key", ["grid.smooth", "block.smooth"])
def test_the_entry_of_smooth_names_the_default_of_the_code(key):
    options = inspect.signature(learn._function(key)).parameters
    text = BASIS[key].default
    assert options["test_method"].default in text and f"window={options['window'].default}" in text
    assert 'ends="empty"' in text
