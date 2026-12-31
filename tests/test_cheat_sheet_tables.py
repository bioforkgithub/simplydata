"""The cheat sheet names the practice table each command needs, and the short texts beside the commands say true things."""

import contextlib
import importlib.util
import io
import re
import sys
from pathlib import Path

import pytest

import simplydata as sdata
from simplydata import SimplydataError, learn
from simplydata._underneath import UNDERNEATH

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
spec = importlib.util.spec_from_file_location("make_cheat_sheet", ROOT / "docs" / "make_cheat_sheet.py")
sheet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sheet)

# these open a window, a browser or a file of their own
NOT_RUN = ("show", "show_in_web_page", "save", "table.save", "table.show_in_web_page")


def _runs(key, tmp_path):
    """None when the command runs as the cheat sheet shows it, else what stopped it."""
    import matplotlib.pyplot as plt

    name = learn._example_table(key) or "marks"
    data = sdata.get_example(name)
    names = {"sdata": sdata, "table": sdata.table(data), "chart": sdata.chart(data)}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            eval(learn._short_example(key).replace("\n", " "), names)
    except (SimplydataError, KeyError) as error:
        return str(error)
    except NameError:  # other, plants ...: the head of the sheet says that they are your own
        return None
    finally:
        plt.close("all")
    return None


def _keys():
    return [key for key in learn._all_keys()
            if learn._short_example(key).startswith(("table.", "chart.")) and key not in NOT_RUN]


@pytest.mark.parametrize("part", range(4))
def test_every_command_runs_on_the_practice_table_beside_it(part, tmp_path, monkeypatch, no_browser):
    monkeypatch.chdir(tmp_path)
    wrong = {}
    for key in _keys()[part::4]:
        if key in sheet.AFTER_STEPS + sheet.OWN_TABLE:
            continue
        stopped = _runs(key, tmp_path)
        if stopped and "is not ready here" not in stopped:  # R, or an R package, is missing on this computer
            wrong[key] = stopped.splitlines()[0]
    assert not wrong


def test_commands_marked_as_needing_steps_do_need_them(tmp_path, monkeypatch, no_browser):
    monkeypatch.chdir(tmp_path)
    for key in sheet.AFTER_STEPS + sheet.OWN_TABLE:
        assert _runs(key, tmp_path), f"{key} runs as it stands: take it off the list in docs/make_cheat_sheet.py"


def test_the_practice_table_stands_under_the_command():
    assert r"\practice{" in sheet.row("draw_lines") and "weather" in sheet.practice_line("draw_lines")
    assert sheet.practice_line("draw_bars") == ""  # "marks", as the head of the sheet says
    assert "after some steps" in sheet.practice_line("draw_forest_plot")
    assert "stand for your own table" in " ".join(sheet.FRONT.split())


def test_public_notes_name_no_test_file():
    named = [f"{entry.word} {entry.option or ''}" for entry in UNDERNEATH.values()
             if re.search(r"\btest_\w+\.py", entry.note or "")]
    assert not named


def test_short_texts_say_what_the_word_does():
    texts = {key: learn._summary(key) for key in learn._all_keys()}
    assert "both ends are known" in texts["sdata.find_path_between_ends"]
    assert "missing number of a distribution" in texts["sdata.find_parameter_that_gives"]
    for word in ("system.turn_into_table", "system.draw_chart"):
        assert len(texts[word]) < 60, texts[word]
    assert "total" in texts["table.add_rolling_column"]  # its example asks for the total
    assert "usually four" in texts["table.check_model_of"]  # some models draw one or five
    assert "is the best" not in texts["table.add_rank_column"] + texts["nums.turn_into_ranks"]


def test_a_confidence_interval_is_not_called_the_range_the_truth_is_very_likely_in():
    """As in the statistics book: about 95 of 100 such ranges hold the true average."""
    for text in (learn.OPTIONS["error="]["text"], sdata.chart(sdata.get_example("marks")).draw_error_bars.__doc__):
        assert "very likely" not in text
        assert "95 of 100 such ranges" in " ".join(text.split())


def test_colab_says_which_rows_the_average_is_of():
    notebook = (ROOT / "docs" / "colab" / "first_steps.ipynb").read_text(encoding="utf-8")
    assert "of the rows we kept (marks above 50)" in notebook
