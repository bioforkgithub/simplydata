"""docs/zen_of_python.md ("simplydata follows the Zen of Python") stays true.

Manish 2026-12-01: "Keep the zen of python on the github page so anyone knows that it follows the doctrines of python
and is not alien to learn. If you know python you know simplydata." So the page must never drift from the code:
- every ```python block on the page runs;
- the Zen text on the page is exactly what Python's own `this` module prints (PEP 20, public domain);
- every habit listed under "Python habits that work in simplydata" really works, each checked on its own here.
"""

import array
import codecs
import contextlib
import datetime
import io
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE_PATH = ROOT / "docs" / "zen_of_python.md"
PAGE = PAGE_PATH.read_text(encoding="utf-8")
BLOCKS = re.findall(r"```python\n(.*?)```", PAGE, flags=re.S)


@pytest.fixture
def quiet_place(tmp_path, monkeypatch):
    """No browser, no windows: matplotlib draws off screen, and files land in tmp_path."""
    import webbrowser

    import matplotlib

    matplotlib.use("Agg")
    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: True)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_the_page_has_runnable_examples():
    assert PAGE.startswith("# simplydata follows the Zen of Python\n")
    assert len(BLOCKS) >= 10


@pytest.mark.parametrize("number", range(len(BLOCKS)))
def test_every_example_on_the_page_runs(number, quiet_place):
    code = BLOCKS[number]
    exec(compile(code, f"{PAGE_PATH.name} example {number + 1}", "exec"), {"__name__": "__zen_page__"})


def test_the_zen_text_is_pythons_own():
    with contextlib.redirect_stdout(io.StringIO()):
        import this
    zen = codecs.decode(this.s, "rot13").strip()
    on_page = PAGE.split("## The Zen of Python", 1)[1].split("```text\n", 1)[1].split("```", 1)[0].strip()
    assert on_page == zen
    assert ("The Zen of Python, by Tim Peters (PEP 20, public domain): https://peps.python.org/pep-0020/") in PAGE


# Each habit on the page, by a piece of its line, and the check that it works.
def _numbers():
    import simplydata as sdata

    return sdata.number_list([3, 1, 2])


def _check_len():
    import simplydata as sdata

    assert len(_numbers()) == 3
    assert len(sdata.get_example("marks")) == 54


def _check_for():
    assert [x for x in _numbers()] == [3, 1, 2]


def _check_in():
    assert 2 in _numbers()
    assert 7 not in _numbers()


def _check_builtins():
    numbers = _numbers()
    assert (sum(numbers), min(numbers), max(numbers)) == (6, 1, 3)
    assert sorted(numbers) == [1, 2, 3]
    assert list(numbers) == [3, 1, 2]


def _check_made_from():
    import simplydata as sdata

    assert list(sdata.number_list(range(1, 6))) == [1, 2, 3, 4, 5]
    assert list(sdata.number_list((1, 2, 3))) == [1, 2, 3]
    assert list(sdata.number_list(array.array("d", [1.5, 2.5]))) == [1.5, 2.5]


def _check_tables_from():
    import simplydata as sdata

    for made in (sdata.table({"name": ["Asha", "Ben"], "marks": [61, 70]}),
                 sdata.table([{"name": "Asha", "marks": 61}, {"name": "Ben", "marks": 70}])):
        assert len(made) == 2
        assert made.get_column_names() == ["name", "marks"]
        assert list(made.get_column("marks")) == [61, 70]


def _check_path():
    import simplydata as sdata

    table = sdata.get_example("marks")
    table.save(Path("marks.csv"))
    assert Path("marks.csv").is_file()
    assert len(sdata.table(Path("marks.csv"))) == 54


def _check_datetime():
    import simplydata as sdata

    rain = sdata.table({"day": [datetime.datetime(2026, 1, 1), datetime.datetime(2026, 2, 1, 9, 30)],
                        "rain": [4, 0]})
    assert rain._frame.schema["day"].is_temporal()
    rain.find_total_of("rain", for_each_group_in="day", every="month")  # a date word: it stops on a column of text
    assert len(rain) == 2


def _check_plain_number():
    import simplydata as sdata

    average = sdata.get_example("marks").find_average_of("marks")
    assert isinstance(average, float)
    assert float(average) == pytest.approx(64.9074074, abs=1e-6)
    assert round(average, 1) == 64.9
    assert f"{average:.1f}" == "64.9"


def _check_help_dir():
    import simplydata as sdata

    table = sdata.get_example("marks")
    shown = io.StringIO()
    with contextlib.redirect_stdout(shown):
        help(table.find_average_of)
        help(table)
        help(_numbers())
    assert "The average (mean) of a column" in shown.getvalue()
    assert "find_average_of" in dir(table)
    assert "find_average" in dir(_numbers())


HABITS = {
    "`len()` counts": _check_len,
    "`for x in numbers:`": _check_for,
    "`in` asks": _check_in,
    "`sum()`, `min()`, `max()`, `sorted()` and `list()`": _check_builtins,
    "a `range`, a `tuple` or an `array.array`": _check_made_from,
    "a dict of lists or from a list of dicts": _check_tables_from,
    "`pathlib.Path`": _check_path,
    "`datetime.datetime`": _check_datetime,
    "`float()`, `round()` and f-strings": _check_plain_number,
    "`help()` and `dir()`": _check_help_dir,
}


def _habit_lines():
    section = PAGE.split("## Python habits that work in simplydata", 1)[1].split("```", 1)[0]
    return [line for line in section.splitlines() if line.startswith("- ")]


def test_every_habit_on_the_page_has_a_check():
    lines = _habit_lines()
    assert len(lines) == len(HABITS)
    for line in lines:
        assert sum(key in line for key in HABITS) == 1, line


@pytest.mark.parametrize("habit", list(HABITS))
def test_every_habit_on_the_page_works(habit, quiet_place):
    HABITS[habit]()


def test_the_readme_points_to_the_page():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    top = readme[:readme.index("## Install")]
    assert ("If you know Python, you know simplydata: it follows [the Zen of Python](docs/zen_of_python.md).") in top
    assert "https://github.com/bioforkgithub/simplydata/blob/main/docs/zen_of_python.md)" in top
