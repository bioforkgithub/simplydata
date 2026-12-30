"""30 days of simplydata: the days (learn_days.py), the words that show them and the printable guide."""

import datetime
import importlib.util
import json
import re
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pytest

import simplydata as sdata
from simplydata import learn, learn_days

ROOT = Path(__file__).resolve().parents[1]
TRACKS = learn_days.TRACK_NAMES
DAYS = range(1, learn_days.DAYS_IN_A_TRACK + 1)
EXTRA = learn_days.EXTRA_DAYS
ALL_DAYS = [(t, n) for t in TRACKS for n in list(DAYS) + list(EXTRA)]
START = datetime.date(2026, 11, 2)


def _run(code, folder, monkeypatch):
    monkeypatch.chdir(folder)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        exec(compile(code, "<day code>", "exec"), {"__name__": "__main__"})
    plt.close("all")


# ---------------------------------------------------------------- every piece of code runs
@pytest.mark.parametrize("where, code", learn_days.all_code(), ids=[w for w, _ in learn_days.all_code()])
def test_every_example_and_answer_runs(where, code, tmp_path, monkeypatch, capsys):
    _run(code, tmp_path, monkeypatch)
    for name in re.findall(r'\.save(?:fig)?\("([^"]+)"', code):
        assert (tmp_path / name).stat().st_size > 0, name


@pytest.mark.parametrize("unit, code, shows", [(name, c, s) for name, u in learn_days.UNITS.items()
                                               for c, s, _ in u.get("errors", [])])
def test_errors_made_on_purpose_say_what_the_day_says(unit, code, shows):
    with pytest.raises(BaseException) as found:
        exec(compile("import simplydata as sdata\n" + code, "<error>", "exec"), {})
    assert shows in str(found.value), unit


# ---------------------------------------------------------------- the shape of the 30 days
MANUAL_ONLY = {learn.lesson_number(title) for title in learn_days.MANUAL_ONLY_LESSONS}


@pytest.mark.parametrize("track", TRACKS)
def test_each_track_has_thirty_days_and_every_everyday_lesson(track):
    assert len(learn_days.DAYS[track]) == 30 + len(EXTRA) and EXTRA == (31, 32)
    assert [learn_days.plan(track, n)["kind"] for n in EXTRA] == ["extra", "extra"]
    assert "extra" not in {learn_days.plan(track, n)["kind"] for n in DAYS}
    taught = {n for n in list(DAYS) + list(EXTRA) for n in learn_days.plan(track, n)["lessons"]}
    assert set(range(1, len(learn.LESSONS) + 1)) - MANUAL_ONLY <= taught, f"{track} misses lessons"
    assert not taught & MANUAL_ONLY, "the manual-only lessons are not days of their own"
    kinds = {n: learn_days.plan(track, n)["kind"] for n in DAYS}
    for review in (7, 14, 21):
        assert kinds[review] == "review", (track, review)
    assert kinds[29] == "final"
    assert sum(k == "project" for k in kinds.values()) >= 2


def test_the_python_track_follows_its_outline():
    """The order of 2026-11-23: a table on day 2, a test on day 4, charts woven in, the dense days split."""
    lessons = {n: learn_days.plan("python", n)["lessons"] for n in list(DAYS) + list(EXTRA)}
    assert lessons[1] == [1, 2] and lessons[2] == [9, 10]
    assert [lessons[n] for n in (3, 4, 5, 6)] == [[12], [14], [11], [3, 4]]
    assert [lessons[n] for n in (8, 9, 10, 11, 12, 13)] == [[14], [5, 6], [], [7, 8], [15], [13]]
    assert [lessons[n] for n in (15, 16, 17, 18, 19)] == [[16], [21, 16], [19], [20], [18]]
    time_series = {learn.lesson_number(t) for t in (learn.TIME_SERIES_LESSON, learn.CYCLES_LESSON)}
    assert set(lessons[20]) == time_series, "the time series lessons have a day of their own"
    assert [lessons[n] for n in EXTRA] == [[17], [18]], "patterns and power are extra days"
    assert [learn_days.plan("python", n)["kind"] for n in range(22, 28)] == ["project"] * 6
    assert learn_days.plan("python", 28)["kind"] == "review"


def test_the_beginner_track_starts_with_python():
    for n in (1, 2, 3):
        p = learn_days.plan("beginner", n)
        assert p["examples"] or p["errors"], n
    assert learn_days.plan("beginner", 1)["lessons"] == []
    assert 9 in learn_days.plan("beginner", 2)["lessons"], "a real practice table on day 2"
    assert 1 in learn_days.plan("beginner", 4)["lessons"]
    lessons = {n: learn_days.plan("beginner", n)["lessons"] for n in DAYS}
    assert [lessons[n] for n in (17, 18, 19)] == [[16], [16], [16]], "models are split over three days"


@pytest.mark.parametrize("track", TRACKS)
def test_a_new_user_meets_a_table_early_and_a_test_within_a_week_and_charts_are_woven_in(track):
    days_with = lambda lesson: [n for n in DAYS if lesson in learn_days.plan(track, n)["lessons"]]  # noqa: E731
    assert days_with(9)[0] <= 3, "the first table lesson"
    assert days_with(14)[0] <= 8, "the first test"
    chart_days = sorted({n for lesson in range(1, 9) for n in days_with(lesson)})
    assert 3 <= len(chart_days) <= 5 and chart_days[-1] - chart_days[0] >= 8, chart_days


@pytest.mark.parametrize("track, number", ALL_DAYS)
def test_every_day_is_complete(track, number):
    p = learn_days.plan(track, number)
    assert p["goal"].endswith(".") and p["goal"].count(". ") == 0, "the goal is one sentence"
    assert p["do"] and p["task"]
    assert len(p["solutions"]) == len(p["task"]), "one worked answer for each task"
    for code, explain in p["solutions"]:
        assert explain.strip() and "\n" not in explain
        assert "sdata." not in code or code.startswith("import simplydata as sdata\n") or \
            "\nimport simplydata as sdata\n" in code, "a worked answer runs on its own"
    for key in p["words"]:
        assert key in learn._all_keys(), key
        assert learn._lookup(learn_days.help_name(key)) == key, key
    for n in p["lessons"]:
        assert 1 <= n <= len(learn.LESSONS)


@pytest.mark.parametrize("track, number", ALL_DAYS)
def test_warm_ups_ask_about_earlier_days(track, number):
    warm = learn_days.warm_up(track, number)
    kind = learn_days.plan(track, number)["kind"]
    if number == 1:
        assert warm == []
        return
    assert len(warm) >= 3
    assert all(1 <= source < number for _, _, source in warm)
    assert len({q for q, _, _ in warm}) == len(warm), "no question twice on one day"
    if kind in ("review", "final"):
        assert len(warm) >= 6
        assert len({s for _, _, s in warm}) >= 6, "a review mixes many days"
    if kind == "learn" and number >= 9:
        sources = [s for _, _, s in warm]
        assert number - 1 in sources or not learn_days._has_recall(track, number - 1)
        assert min(sources) <= number - 7, "spaced: something from about a week ago"


@pytest.mark.parametrize("track", TRACKS)
def test_core_words_come_back_after_3_and_7_days_and_in_the_final_test(track):
    final = next(n for n in DAYS if learn_days.plan(track, n)["kind"] == "final")
    final_questions = {q for q, _, _ in learn_days.warm_up(track, final)}
    taught = 0
    for n in DAYS:
        for q, _ in learn_days._spaced_of(track, n):
            taught += 1
            for later in (n + 3, n + 7):
                if later <= len(DAYS):
                    assert q in {w for w, _, _ in learn_days.warm_up(track, later)}, (track, n, later, q)
            assert q in final_questions, (track, n, q)
    assert taught >= 6  # z-scores, interval=95, shuffling, compare_matched, time windows, trend


@pytest.mark.parametrize("track", TRACKS)
def test_every_question_comes_up(track):
    """Every recall question of every day is asked at least once later in the track: the final test asks
    the questions that have not come up yet."""
    asked = {q for n in DAYS for q, _, _ in learn_days.warm_up(track, n)}
    final = next(n for n in DAYS if learn_days.plan(track, n)["kind"] == "final")
    for n in range(1, final):
        for q, _ in learn_days._recall_of(track, n):
            assert q in asked, (track, n, q)


@pytest.mark.parametrize("track, number", ALL_DAYS)
def test_no_day_holds_more_than_about_two_lessons(track, number):
    p = learn_days.plan(track, number)
    if p["kind"] == "learn":
        assert len(p["lessons"]) <= 2, (track, number, p["lessons"])
        assert len(p["units"]) <= 3, (track, number, p["units"])


# Words of the parts left to the manual: the 30 days neither teach them nor ask about them.
MANUAL_ONLY_WORDS = ("find_where_smallest", "find_where_biggest", "sdata.solve", "find_values_at", "make_map_of", "compare_risks",
                     "compare_to_truth", "find_agreement_between", "forecast", "spectrum", "add_filtered_column",
                     "check_steady", "sdata.system", "step_response", "with_feedback")


def test_recall_and_tasks_leave_out_the_manual_only_parts():
    for name, unit in learn_days.UNITS.items():
        texts = [q + a for q, a in unit.get("recall", []) + unit.get("spaced", [])]
        texts += unit.get("task", []) + [code for code, _ in unit.get("solutions", [])] + unit.get("words", [])
        for text in texts:
            for word in MANUAL_ONLY_WORDS:
                assert word not in text, (name, word)


def test_days_point_to_the_rest_in_the_manual():
    """Each manual-only lesson (and the parts of lessons 19, 20 and 25 left out) is named on a day, in one
    "More in the manual" line."""
    for track in TRACKS:
        more = [line for n in DAYS for line in learn_days.plan(track, n)["do"] if line.startswith("More in the manual")]
        text = " ".join(more)
        for n in sorted(MANUAL_ONLY) + [19, 20, learn.lesson_number(learn.CYCLES_LESSON)]:
            assert f"sdata.show_lesson({n})" in text, (track, n)
        assert len(more) == 3, track


def test_manual_sections_named_by_the_days_exist():
    tex = (ROOT / "docs" / "manual" / "simplydata_manual.tex").read_text(encoding="utf-8")
    manual = (ROOT / "docs" / "manual" / "ideas.tex").read_text(encoding="utf-8") + tex
    for name, unit in learn_days.UNITS.items():
        for label, title in unit.get("manual", []):
            assert re.search(r"\{" + re.escape(title) + r"\}\{" + re.escape(label) + r"\}", manual), (name, label)


# ---------------------------------------------------------------- the words
@pytest.fixture
def on(monkeypatch):
    """Set the date sdata.show_today() sees: on(5) is the 5th day after START (day 1 = START)."""
    def set_day(n):
        monkeypatch.setattr(learn_days, "_date_today", lambda: START + datetime.timedelta(days=n - 1))
    set_day(1)
    return set_day


def _saved():
    return json.loads(learn_days.progress_file().read_text(encoding="utf-8"))


def test_progress_file_follows_the_environment_variable(tmp_path, monkeypatch):
    monkeypatch.setenv("SIMPLYDATA_PROGRESS_FILE", str(tmp_path / "x" / "p.json"))
    assert learn_days.progress_file() == tmp_path / "x" / "p.json"
    monkeypatch.delenv("SIMPLYDATA_PROGRESS_FILE")
    assert learn_days.progress_file() == Path.home() / ".simplydata" / "progress.json"


def test_today_before_starting_explains_and_shows_day_1(on, capsys):
    sdata.show_today()
    out = capsys.readouterr().out
    assert "not started" in out and "sdata.start_30_days()" in out and 'track="beginner"' in out
    assert "Day 1 of 30 (Python track)" in out
    assert not learn_days.progress_file().exists(), "looking is not starting"


def test_start_remembers_the_day_and_shows_day_1(on, capsys):
    sdata.start_30_days(track="beginner")
    out = capsys.readouterr().out
    assert "Beginner track" in out and "Day 1 of 30 (Beginner track)" in out
    assert " ".join(str(learn_days.progress_file()).split()) in " ".join(out.split())
    saved = _saved()
    assert saved["track"] == "beginner" and saved["started"] == START.isoformat()
    assert saved["opened"] == {"1": START.isoformat()}


def test_starting_twice_changes_nothing_and_says_how_to_start_again(on, capsys):
    sdata.start_30_days(track="beginner")
    on(3)
    sdata.show_today()
    capsys.readouterr()
    sdata.start_30_days()
    out = capsys.readouterr().out
    assert "You started" in out and 'start_30_days(track="beginner", start_again=True)' in out
    assert _saved()["track"] == "beginner" and len(_saved()["opened"]) == 2
    sdata.start_30_days(track="python", start_again=True)
    assert _saved()["track"] == "python" and _saved()["opened"] == {"1": (START + datetime.timedelta(days=2)).isoformat()}


def test_today_goes_on_one_day_at_a_time(on, capsys):
    sdata.start_30_days()
    on(2)
    sdata.show_today()
    out = capsys.readouterr().out
    assert "Day 2 of 30" in out and "(day 1)" in out and "sdata.show_answers(2)" in out
    sdata.show_today()  # the same date again: the same day
    assert "Day 2 of 30" in capsys.readouterr().out
    on(3)
    sdata.show_today()
    out = capsys.readouterr().out
    assert "Day 3 of 30" in out and "By the calendar" not in out


def test_after_a_break_today_carries_on_and_says_so_kindly(on, capsys):
    sdata.start_30_days()
    on(2)
    sdata.show_today()
    on(9)
    capsys.readouterr()
    sdata.show_today()
    out = capsys.readouterr().out
    assert "Day 3 of 30" in out
    assert "By the calendar it is day 9" in out and "nothing is lost" in out
    assert "sdata.show_today(follow_calendar=True)" in out
    for scolding in ("missed", "late", "behind", "should have"):
        assert scolding not in out.split("Day 3 of 30")[0]


def test_one_day_off_is_not_mentioned(on, capsys):
    sdata.start_30_days()
    on(3)
    capsys.readouterr()
    sdata.show_today()
    out = capsys.readouterr().out
    assert "Day 2 of 30" in out and "By the calendar" not in out


def test_today_can_follow_the_calendar(on, capsys):
    sdata.start_30_days()
    on(9)
    capsys.readouterr()
    sdata.show_today(follow_calendar=True)
    out = capsys.readouterr().out
    assert "Day 9 of 30" in out and "Days 2 to 8 were not opened" in out
    on(10)
    sdata.show_today()
    assert "Day 10 of 30" in capsys.readouterr().out


def test_next_day_goes_on_now(on, capsys):
    sdata.start_30_days()
    sdata.go_to_next_day()
    sdata.go_to_next_day()
    assert "Day 3 of 30" in capsys.readouterr().out
    assert set(_saved()["opened"]) == {"1", "2", "3"}
    on(2)
    sdata.show_today()
    assert "Day 4 of 30" in capsys.readouterr().out


def test_after_day_30_well_done(on, capsys):
    sdata.start_30_days()
    for _ in range(29):
        sdata.go_to_next_day()
    assert "This is the last day" in capsys.readouterr().out
    sdata.go_to_next_day()
    assert "Well done" in capsys.readouterr().out
    on(40)
    sdata.show_today()
    assert "Well done" in capsys.readouterr().out


def test_day_shows_any_day_without_moving(on, capsys):
    sdata.start_30_days()
    capsys.readouterr()
    sdata.show_day(12)
    out = capsys.readouterr().out
    assert "Day 12 of 30 (Python track)" in out and "Next: sdata.show_day(13)" in out
    assert set(_saved()["opened"]) == {"1"}
    sdata.show_day(5, track="beginner")
    assert "Day 5 of 30 (Beginner track)" in capsys.readouterr().out


def test_day_without_a_number_lists_the_calendar_with_ticks(on, capsys):
    sdata.start_30_days()
    sdata.go_to_next_day()
    capsys.readouterr()
    sdata.show_day()
    out = capsys.readouterr().out
    assert "[x]  1." in out and "[x]  2." in out and "[ ]  3." in out and "[ ] 30." in out
    assert "review" in out and "project" in out


def test_answers_are_not_shown_with_the_questions(on, capsys):
    sdata.show_day(4)
    out = capsys.readouterr().out
    p = learn_days.plan("python", 4)
    for question, answer, _ in p["warm_up"]:
        assert question in out.replace("\n       ", " ")
    assert p["solutions"][0][0].splitlines()[-1] not in out
    sdata.show_answers(4)
    out = capsys.readouterr().out
    assert "Answers to day 4" in out
    for line in p["solutions"][0][0].splitlines():
        assert line in out


def test_answers_without_a_number_is_the_last_day_opened(on, capsys):
    sdata.start_30_days()
    sdata.go_to_next_day()
    capsys.readouterr()
    sdata.show_answers()
    assert "Answers to day 2 (Python track)" in capsys.readouterr().out


@pytest.mark.parametrize("bad", [0, 33, "5", 2.0, True])
def test_wrong_day_number_is_explained(bad):
    with pytest.raises(sdata.SimplydataError, match="days 1 to 30"):
        sdata.show_day(bad)
    with pytest.raises(sdata.SimplydataError, match="days 1 to 30"):
        sdata.show_answers(bad)


@pytest.mark.parametrize("typed, expected", [("Python", "python"), ("beginners", "beginner"), (" BEGINNER ", "beginner")])
def test_tracks_are_understood(typed, expected):
    assert learn_days._track(typed) == expected


def test_wrong_track_says_did_you_mean():
    with pytest.raises(sdata.SimplydataError, match='Did you mean track="beginner"'):
        sdata.start_30_days(track="begginer")
    with pytest.raises(sdata.SimplydataError, match="There are two"):
        sdata.start_30_days(track=3)


def test_a_broken_progress_file_is_not_an_error(on, capsys):
    learn_days.progress_file().parent.mkdir(parents=True, exist_ok=True)
    learn_days.progress_file().write_text("{not json", encoding="utf-8")
    sdata.show_today()
    out = capsys.readouterr().out
    assert "could not be read" in out and "Day 1 of 30" in out
    sdata.start_30_days(start_again=True)
    assert _saved()["track"] == "python"



def _old_file(track, days):
    """A progress file as simplydata wrote it before 2026-11-23: no "course", days of the old order."""
    path = learn_days.progress_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    opened = {str(n): (START + datetime.timedelta(days=n - 1)).isoformat() for n in days}
    path.write_text(json.dumps({"about": "x", "track": track, "started": START.isoformat(), "opened": opened}),
                    encoding="utf-8")


def test_new_files_say_which_order_they_follow(on):
    sdata.start_30_days()
    assert _saved()["course"] == learn_days.COURSE == 2


def test_an_old_file_on_day_1_carries_on_with_day_2(on, capsys):
    _old_file("beginner", [1])
    on(2)
    sdata.show_today()
    out = capsys.readouterr().out
    assert "new order" in out and "Day 2 of 30 (Beginner track)" in out
    assert _saved()["course"] == 2 and set(_saved()["opened"]) == {"1", "2"}
    sdata.show_today()
    assert "new order" not in capsys.readouterr().out, "the note comes once"


def test_an_old_file_at_day_12_keeps_what_was_done_and_fills_the_gaps(on, capsys):
    # beginner, old days 1 to 12: Python, every chart lesson (1 to 8), word families, the first review and lesson 9
    _old_file("beginner", range(1, 13))
    on(13)
    sdata.show_today()
    out = capsys.readouterr().out
    assert "Day 3 of 30 (Beginner track)" in out and "the first day not done yet" in out
    opened = {int(n) for n in _saved()["opened"]}
    assert opened == {1, 2, 3, 4, 7, 9, 11, 13}, opened  # 3 is opened now; 4, 9, 11 and 13 are the chart days
    assert _saved()["opened"]["13"] == (START + datetime.timedelta(days=10)).isoformat(), "the old date is kept"
    for expected in (5, 6, 8, 10, 12, 14):
        sdata.go_to_next_day()
        assert f"Day {expected} of 30" in capsys.readouterr().out


def test_an_old_finished_file_stays_finished(on, capsys):
    for track in TRACKS:
        _old_file(track, range(1, 31))
        on(40)
        sdata.show_today()
        assert "Well done" in capsys.readouterr().out
        assert len(_saved()["opened"]) == 30


def test_extra_days_are_never_opened_by_today(on, capsys):
    sdata.start_30_days()
    for _ in range(29):
        sdata.go_to_next_day()
    capsys.readouterr()
    sdata.show_day(31)
    out = capsys.readouterr().out
    assert "Extra day 31" in out and "never opens it" in out and "sdata.show_day(32)" in out
    sdata.go_to_next_day()
    assert "Well done" in capsys.readouterr().out
    assert set(_saved()["opened"]) == {str(n) for n in DAYS}


def test_days_passed_over_with_the_calendar_stay_passed_over(on, capsys):
    sdata.start_30_days()
    on(5)
    sdata.show_today(follow_calendar=True)
    assert _saved()["skipped"] == [2, 3, 4]
    sdata.go_to_next_day()
    assert "Day 6 of 30" in capsys.readouterr().out

def test_other_names_point_to_the_30_days(capsys):
    with pytest.raises(sdata.SimplydataError, match="start_30_days"):
        sdata.tutorial()
    sdata.help("course")
    assert "start_30_days" in capsys.readouterr().out


def test_lesson_1_and_help_tell_learners_about_the_30_days(capsys):
    sdata.show_lesson(1)
    assert "sdata.start_30_days()" in capsys.readouterr().out
    sdata.help()
    assert "sdata.start_30_days()" in capsys.readouterr().out


# ---------------------------------------------------------------- the printable guide
GUIDE = ROOT / "docs" / "manual" / "simplydata_30_days.tex"


def _make_guide():
    spec = importlib.util.spec_from_file_location("make_30_days", ROOT / "docs" / "make_30_days.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_guide_is_up_to_date():
    """The guide's LaTeX is made from learn_days.py (with the manual's page numbers written in it)."""
    guide = _make_guide()
    written = GUIDE.read_text(encoding="utf-8")
    from make_dictionary import fingerprint_in, pages_in

    assert written == guide.make(pages_in(written), fingerprint_in(written)), "Run: python docs/make_manual.py --no-run"
    assert (ROOT / "docs" / "manual" / "simplydata_30_days.pdf").is_file()


def test_guide_pages_come_from_this_manual():
    _make_guide()
    from make_dictionary import fingerprint_in, manual_fingerprint

    assert fingerprint_in(GUIDE.read_text(encoding="utf-8")) == manual_fingerprint(), \
        "The manual changed: run python docs/make_manual.py --no-run to rebuild all three"


def test_guide_has_every_day_with_its_answers_and_manual_pages():
    guide = _make_guide()
    from make_dictionary import pages_in

    written = GUIDE.read_text(encoding="utf-8")
    # Extra days get no day pages in the printed guide, only a line under each calendar (checked below)
    for track, number in [(t, n) for t in TRACKS for n in DAYS]:
        assert f"{{{guide.day_label(track, number)}}}" in written
        assert re.search(r"\\answerday\{" + str(number) + r"\}\{[^}]*\}\{" + re.escape(guide.answers_label(track, number)), written)
        for n in learn_days.plan(track, number)["lessons"]:
            assert f"\\manualpage{{lesson:{n}}}" in written
    pages = pages_in(written)
    assert pages and all(page.isdigit() and anchor for page, anchor in pages.values())
    assert written.count(r"\daystart{") == 60
    assert written.count("Extra days, optional, after the 30: ") == len(TRACKS)
    for number in EXTRA:
        assert f"day {number}, " in written and not any(f"{{{guide.day_label(t, number)}}}" in written for t in TRACKS)


@pytest.mark.parametrize("track", TRACKS)
def test_the_model_words_of_lesson_21_come_back_spaced_and_in_the_final_test(track):
    """Each core word of a release gets recall questions about 3 and 7 days after it is taught, and the
    final test asks for it from memory (retrieval practice and spacing)."""
    taught = next(n for n in DAYS if 21 in learn_days.plan(track, n)["lessons"])
    questions = {q for q, _ in learn_days.UNITS["lesson21"]["recall"]}
    asked = sorted(n for n in DAYS for q, _, _ in learn_days.warm_up(track, n) if q in questions)
    assert any(2 <= n - taught <= 4 for n in asked), asked
    assert any(6 <= n - taught <= 8 for n in asked), asked
    final = learn_days.plan(track, 29)
    assert final["kind"] == "final" and any("compare_models" in code for code, _ in final["solutions"])


def test_lesson_tasks_are_asked_on_the_day_they_are_taught():
    # Lessons 19 and 20 are taught in part (examples 1 and 2): only their tasks 1 and 2 are set, as task 3 is
    # about example 3 (manual only). Of lesson 25 only example 3 (peaks and dips) is taught, with its task 3.
    from simplydata import learn_days

    for unit, n in (("fitting", 19), ("distributions", 20)):
        do = learn_days.UNITS[unit]["do"][0]
        assert "examples 1 and 2" in do and "tasks 1 and 2" in do and f"sdata.show_lesson({n}, solutions=True)" in do
        assert "lesson's tasks" not in do
        # lesson 19 also has tasks 4 and 5 (S3a-2: growth curves and dose-response, manual only)
        assert len(learn.LESSONS[n - 1]["task"]) == {19: 5, 20: 3}[n]
    cycles = learn.lesson_number(learn.CYCLES_LESSON)
    do = " ".join(learn_days.UNITS["time_series"]["do"])
    assert f"sdata.show_lesson({cycles}), example 3 only" in do and "task 3" in do
    assert "find_dips" in learn.LESSONS[cycles - 1]["task"][2] or "dips" in learn.LESSONS[cycles - 1]["task"][2]


# ---------------------------------------------------------------- the worked answers say what the programs print
def _printed_by(code, folder, monkeypatch, capsys):
    """What a program prints, on one line, with its names (to look at its tables and charts afterwards)."""
    monkeypatch.chdir(folder)
    capsys.readouterr()
    names = {"__name__": "__main__"}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        exec(compile(code, "<day code>", "exec"), names)
    plt.close("all")
    return " ".join(capsys.readouterr().out.split()), names


# (unit, which answer, words of the answer, words of the printout that prove them)
ANSWERS_WITH_NUMBERS = [
    ("first_table", 0, "10 warm months", "Kept 10 of 36 rows"),
    ("first_table", 0, "68.7 in Rainbridge and 32.4 in Sunnyvale. Frostby has no month that warm",
     '"city": Rainbridge 68.67, Sunnyvale 32.43. The column'),
    ("lesson9", 0, "180 rows, 90 for each shop", "Northgate 90, Southside 90"),
    ("lesson11", 0, "Two cells stay empty", "2 cells stayed empty"),
    ("tests_a", 0, "3.40 marks lower (95 % CI -6.82 to 0.009; p = 0.051)",
     "no is 3.40 lower (95 % CI of the difference -6.82 to 0.00914"),
    ("tests_b", 0, "53 of 115 pupils passed with breakfast and 25 of 65 without it", "no: no 40, yes 25 yes: no 62, yes 53"),
    ("tests_b", 0, "V = 0.074 and p = 0.404", "Cramer's V = 0.0739"),
    ("choose_test", 0, "Science is 6.89 higher (95 % CI -3.09 to 16.9, p = 0.164)", "-3.09 to 16.9"),
    ("choose_test", 1, "7.94 hours, against 8 (p = 0.390)", "(p = 0.390)"),
    ("lesson15", 0, "on average 6.88 degrees warmer than Rainbridge", "the average of Rainbridge is 6.88 lower"),
    ("lesson15", 0, "Rainbridge 9.06 warmer than Frostby", "the average of Frostby is 9.06 lower"),
    ("models_one", 0, "2.82 more marks for each extra hour (95 % CI 2.29 to 3.34)", '2.82 more "marks" (95 % CI 2.29 to 3.34)'),
    ("models_kinds", 0, "0.950 times as many days absent (95 % CI 0.788 to 1.15, p = 0.592)",
     "0.950 times as high (95 % CI 0.788 to 1.15)"),
    ("models_mixed", 0, "About 27 %", "about 27 %"),
    ("models_mixed", 0, "2.98 more marks (95 % CI 1.41 to 4.55)", '2.98 more "marks" (95 % CI 1.41 to 4.55)'),
    ("lesson21", 0, "five pictures", "in five pictures"),
    ("lesson17", 0, "silhouette 0.21", "no real structure"),
    ("fitting", 0, "Cherria: b = -0.819", "b = -0.819"),
    ("time_series", 0, "autocorrelation 0.97", "autocorrelation 0.966"),
    ("time_series", 0, "0.0854 a year", "(0.0854 a year)"),
    ("review_p21", 0, "p = 0.216", "(p = 0.216)"),
    ("review_p21", 0, "1.33 (95 % CI 0.795 to 2.24)", "hazard ratio 1.33 (95 % CI 0.795 to 2.24)"),
    ("review_p21", 0, "1.05 (1.03 to 1.08)", "hazard ratio 1.05 (95 % CI 1.03 to 1.08)"),
    ("review_b21", 0, "Harvey-Collier test, p = 0.007", "(p = 0.007)"),
    ("proj_tests", 0, "3.40 marks lower (95 % CI -6.82 to 0.009; p = 0.051)", "-6.82 to 0.00914"),
    ("proj_tests", 0, "r = 0.24, p = 0.002", "r = 0.24"),
    ("proj_model", 0, "3.21 more (95 % CI 1.04 to 5.38, p = 0.004)", '"marks" is 3.21 higher (95 % CI 1.04 to 5.38)'),
    ("proj_model", 0, "2.82 marks alone, 2.44 in the model", '2.44 more "marks"'),
    ("proj_model", 0, "2.82 marks alone", 'goes up by 2.82 for each 1 more "sleep"'),
    ("proj_model", 0, "The model has 161 rows", "(161 rows)"),
    ("bproj_a", 0, "49.7 marks on average with breakfast, 46.3 without", "no 46.29, yes 49.7"),
    ("bproj_a", 0, "19 sleep cells are empty", '19 empty cells in "sleep" were skipped'),
    ("bproj_b", 0, "(46.3 and 49.7)", "46.3 in no and 49.7 in yes"),
    ("bproj_b", 0, "3.40, 95 % CI -0.009 to 6.82", "-6.82 to 0.00914"),
    ("final_test", 1, "chi-square = 18.1, p < 0.0001", "chi-square = 18.1"),
    ("final_test", 1, "the AIC drops by 16.1", "(by 16.1)"),
]


@pytest.mark.parametrize("unit, which, said, printed", ANSWERS_WITH_NUMBERS,
                         ids=[f"{u}-{said[:25]}" for u, _, said, _ in ANSWERS_WITH_NUMBERS])
def test_worked_answers_give_the_answer_that_is_printed(unit, which, said, printed, tmp_path, monkeypatch, capsys):
    code, explain = learn_days.UNITS[unit]["solutions"][which]
    assert said in explain
    assert printed in _printed_by(code, tmp_path, monkeypatch, capsys)[0]


def test_the_results_paragraph_of_the_project_has_the_numbers_of_the_whole_script(tmp_path, monkeypatch, capsys):
    """Day 27 (the text) quotes what day 28 (the whole script) prints; the sign is turned, breakfast first."""
    text = learn_days.UNITS["proj_text"]["solutions"][0][1]
    printed, _ = _printed_by(learn_days.UNITS["proj_finish"]["solutions"][0][0], tmp_path, monkeypatch, capsys)
    for said, shown in (("49.7 against 46.3", "46.3 in no and 49.7 in yes"), ("-0.009 to 6.82", "-6.82 to 0.00914"),
                        ("p = 0.051", "(p = 0.051)"), ("(95 % CI 1.04 to 5.38, p = 0.004)", "3.21 higher (95 % CI 1.04 to 5.38)"),
                        ("161 pupils", "(161 rows)"), ("12 schools", '12 groups in "school"')):
        assert said in text and shown in printed, said


def test_the_project_allows_for_the_schools_in_every_model():
    for unit in ("proj_model", "proj_finish", "final_test"):
        for code, _ in learn_days.UNITS[unit]["solutions"]:
            for call in re.findall(r"table\.(?:explain|compare_models|check_model_of)\(.*?\)(?=\n|$)", code, re.S):
                assert 'grouped_by="school"' in call, (unit, call)
    for unit in ("proj_tests", "proj_text", "bproj_b"):
        assert "12 schools" in learn_days.UNITS[unit]["solutions"][0][1], unit


def test_the_small_project_keeps_every_mark(tmp_path, monkeypatch, capsys):
    """Day 26 must average the same 180 marks as day 27 (it threw 19 of them away)."""
    code = learn_days.UNITS["bproj_a"]["solutions"][0][0]
    table = _printed_by(code, tmp_path, monkeypatch, capsys)[1]["table"]
    assert len(table.as_pandas()) == 180


def test_the_cities_are_compared_within_the_same_months():
    """The cities of the weather table share their 12 months: matched, not independent."""
    codes = [code for _, code in learn_days.all_code()]
    for lesson in learn.LESSONS:
        codes += [code for code, _ in lesson["solutions"]] + ["\n".join(c for c, _ in steps) for _, steps in lesson["parts"]]
    compared = 0
    for code in codes:
        for call in re.findall(r"\.compare_[a-z_]+\([^\n]*", code):
            if 'for_each_group_in="city"' in call:
                assert 'matched_by="month"' in call, call
                compared += 1
            compared += '.compare_matched_columns("Sunnyvale"' in call
    assert compared == 3


def test_the_temperature_of_the_cities_is_not_compared_as_matched_columns():
    """All 12 months rank the cities alike (Kendall's W = 1): with R, compare_matched_columns stops on that table."""
    weather = sdata.table(sdata.get_example("weather")).as_pandas()
    ranks = weather.pivot(index="month", columns="city", values="temperature").rank(axis=1)
    assert len(ranks.drop_duplicates()) == 1
    for code in (learn.LESSONS[13]["solutions"][1][0], learn_days.UNITS["lesson15"]["solutions"][0][0]):
        assert "temperature" in code and "compare_matched_columns" not in code


def test_panels_a_and_b_of_the_project_figure_share_a_label_and_no_legend_covers_the_dots():
    code = learn_days.UNITS["proj_figures"]["solutions"][0][0]
    assert code.count('.label_y("Mark (out of 100)")') == 2
    assert "b.put_legend_at_bottom()" in code


def test_the_tasks_of_lesson_14_are_set_once_and_after_their_examples():
    first, second = (" ".join(learn_days.UNITS[u]["do"]) for u in ("tests_a", "tests_b"))
    assert len(learn.LESSONS[13]["task"]) == 4
    assert "do tasks 1 and 3 of the lesson" in first and "do tasks 2 and 4 of the lesson" in second
    # task 2 needs matched measurements, which are example 8: a day of tests_b
    assert "matched_by=" in learn.LESSONS[13]["solutions"][1][0] and "examples 4, 6, 7 and 8" in second
    for do in (first, second):
        assert "the lesson's tasks" not in do


# ---------------------------------------------------------------- a plain install: each stop is announced
class _NotInstalled:
    """Makes the optional packages look as if they were not installed."""

    PACKAGES = ("plotly", "xarray", "h5netcdf", "h5py", "sympy", "matplotlib_venn", "duckdb", "control")

    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in self.PACKAGES:
            raise ModuleNotFoundError(f"No module named {name!r}", name=name)


@pytest.fixture
def plain_install(monkeypatch):
    import sys

    from simplydata import _r

    for name in [m for m in sys.modules if m.split(".")[0] in _NotInstalled.PACKAGES]:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setattr(sys, "meta_path", [_NotInstalled(), *sys.meta_path])
    monkeypatch.setattr(_r, "r_ready", lambda packages=(): False)
    monkeypatch.setattr(_r, "_STATE", {"missing": "R", "error": "not installed"})


def _examples_asked_for(do, n):
    """The numbers of the examples of lesson n that a day asks for: every one, or those it names."""
    named = re.search(rf"show_lesson\({n}\)?[^:]*?, examples? ([\d, ]+(?:(?:and|to) \d+)?)", do)
    if not named:
        return range(1, len(learn.LESSONS[n - 1]["parts"]) + 1)
    numbers = [int(x) for x in re.findall(r"\d+", named[1])]
    return range(numbers[0], numbers[-1] + 1) if " to " in named[1] else numbers


@pytest.mark.parametrize("unit, n", [(u, n) for u, d in learn_days.UNITS.items() for n in d["lessons"]
                                     if not u.startswith(("proj_", "bproj_"))])
def test_a_plain_install_stops_only_where_the_day_says_so(unit, n, tmp_path, monkeypatch, plain_install):
    """Without R and the extras, an example a day asks for may stop only if the day page names it and what it needs."""
    do = " ".join(learn_days.UNITS[unit].get("do", [learn_days._lesson_do(n)]))
    stops = {}
    for i in _examples_asked_for(do, n):
        try:
            _run("\n".join(code for code, _ in learn.LESSONS[n - 1]["parts"][i - 1][1]), tmp_path, monkeypatch)
        except sdata.SimplydataError as error:
            stops[i] = str(error)
    for i, message in stops.items():
        extra = re.search(r"simplydata\[(?!r\])\w+\]", message)
        needed = extra[0] if extra else "needs R"
        said = re.search(rf"[Ee]xample {i}\b[^.]*? needs", do) and needed in do
        assert said or (needed == "needs R" and learn_days.UNITS[unit].get("needs_r")), (unit, n, i, message)
