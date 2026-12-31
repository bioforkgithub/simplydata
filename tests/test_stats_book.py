"""The book "Statistics with simplydata" (docs/make_stats_book.py, docs/stats_book/).

Every statistics word and option of simplydata has one chapter, and every topic of the checklist is in one place: a
chapter, or the appendix "Not in simplydata yet". The tests of the entries run for the chapters that are written;
for a chapter not written yet they are skipped with the reason "chapter N not written yet", so the test output says
honestly what is missing. The entries' code is taken from examples that are already tested, uses only current
simplydata words and reads only the practice tables; the .tex is what make_stats_book.py writes now.
"""

from __future__ import annotations

import ast
import inspect
import re
import sys
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))

import make_stats_book  # noqa: E402
from stats_book import glossary, plan  # noqa: E402

from simplydata import learn  # noqa: E402
from simplydata._method_basis import BASIS, REFERENCES  # noqa: E402
from simplydata._underneath import UNDERNEATH  # noqa: E402

NETWORK = ("socket", "urllib", "http", "requests", "ftplib", "smtplib", "telnetlib", "webbrowser", "clipboard",
           "pyperclip", "asyncio")
NOT_SIMPLYDATA = {"pd", "np", "plt", "pandas", "numpy", "matplotlib", "scipy", "statsmodels", "pl", "polars", "sp"}


def _need_written(chapter: plan.Chapter) -> None:
    if not chapter.built:
        pytest.skip(f"chapter {chapter.number} not written yet ({chapter.title})")


def _words(text: str) -> int:
    return len(re.findall(r"\w+", text))


# ---------------------------------------------------------------- the plan
def test_the_21_chapters_are_numbered_in_order_with_plain_file_names():
    assert [c.number for c in plan.CHAPTERS] == list(range(1, 22))
    for c in plan.CHAPTERS:
        assert re.fullmatch(rf"ch{c.number:02d}_[a-z_]+", c.folder), c.folder
        assert c.title and c.title[0].isupper() and not c.title.endswith(".")


def test_every_statistics_word_is_in_exactly_one_chapter():
    words = plan.stats_words()
    placed: dict[str, list[int]] = {}
    for c in plan.CHAPTERS:
        for w in c.words:
            placed.setdefault(w, []).append(c.number)
    assert not set(words) - set(placed), f"statistics words in no chapter of plan.py: {sorted(set(words) - set(placed))}"
    twice = {w: n for w, n in placed.items() if len(n) > 1}
    assert not twice, f"words in more than one chapter: {twice}"
    # only current words: a word of the plan that is no longer a statistics word of simplydata.learn fails
    assert not set(placed) - set(words), f"not current statistics words: {sorted(set(placed) - set(words))}"


def test_a_left_out_word_is_a_statistics_word_with_a_reason():
    in_groups = {k for g, keys in learn.GROUPS if g in plan.STATS_GROUPS for k in keys}
    for word, reason in plan.LEFT_OUT.items():
        assert word in in_groups and reason.strip(), word
    assert set(plan.STATS_GROUPS) <= {g for g, _ in learn.GROUPS}


def test_every_option_entry_of_a_statistics_word_has_one_chapter():
    keys = plan.option_keys()
    assert all(plan.chapter_of(k) in range(1, 22) for k in keys)
    # an option moved to another chapter is a current option entry, and really moves
    unknown = sorted(set(plan.OPTION_CHAPTERS) - set(keys))
    assert not unknown, f"OPTION_CHAPTERS names keys that are not option entries of BASIS or UNDERNEATH: {unknown}"
    same = [k for k, n in plan.OPTION_CHAPTERS.items() if n == plan.home_of(k.split(" ")[0])]
    assert not same, f"these options are already in their word's chapter: {same}"


def test_a_chapter_file_exists_exactly_when_the_chapter_is_written():
    for c in plan.CHAPTERS:
        path = make_stats_book.BOOK / f"{c.folder}.py"
        assert path.exists() == c.built, f"{path.name}: built={c.built}"


# ---------------------------------------------------------------- the checklist
def test_every_checklist_topic_is_in_one_place():
    rows = plan.checklist()
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids)), "an ID is twice in checklist.csv"
    for r in rows:
        where = f"{r['id']} ({r['topic']})"
        assert r["status"] in plan.STATUSES, where
        assert 1 <= r["chapter"] <= 21 and r["importance"] in (1, 2, 3) and r["topic"] and r["area"], where
        if r["status"] == "covered":  # in its chapter only
            assert not r["missing"] and not r["who_does_it_today"], where
        else:  # in the appendix, with who does it today; a partly covered topic says what is missing
            assert r["who_does_it_today"], where
            assert bool(r["missing"]) == (r["status"] == "partly"), where


def test_the_appendix_holds_every_gap_and_every_missing_part():
    gaps = {r["id"] for r in plan.checklist() if r["status"] == "gap"}
    partly = {r["id"] for r in plan.checklist() if r["status"] == "partly"}
    assert {r["id"] for r in plan.appendix()} == gaps | partly
    tex = make_stats_book._appendix()
    for r in plan.appendix():
        assert make_stats_book.esc(f"{r['id']}. ") in tex, r["id"]


def test_each_appendix_topic_says_where_to_learn_it_and_how_to_do_it_today():
    """learn_here: the official page of the function that does it; how_today: simplydata's hand-over words only."""
    words = _word_functions()
    tex = make_stats_book._appendix()
    for r in plan.appendix():
        where = f"{r['id']} ({r['topic']})"
        assert re.fullmatch(r"https://\S+", r.get("learn_here") or ""), f"{where}: no https learn_here"
        how = r.get("how_today") or ""
        assert how.endswith(".") and _words(how) <= 25, f"{where}: how_today is empty or over 25 words"
        named = re.findall(r"\b(?:table|numbers|formula|chart|sdata)\.(\w+)\(", how)
        assert named, f"{where}: how_today names no simplydata word"
        assert not [w for w in named if w not in words], f"{where}: {named} are not all current simplydata words"
        assert r"\url{" + r["learn_here"] + "}" in tex, f"{where}: the appendix does not print its link"
    for r in plan.checklist():
        if r["status"] == "covered":  # a topic simplydata does has no pointer elsewhere
            assert not r.get("learn_here") and not r.get("how_today"), r["id"]


# ---------------------------------------------------------------- the entries of the written chapters
@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_entries_explain_each_word_and_option_of_the_chapter_once(chapter):
    _need_written(chapter)
    listed = [k for e in plan.entries(chapter) for k in e.keys]
    twice = sorted({k for k in listed if listed.count(k) > 1})
    assert not twice, f"keys in more than one entry: {twice}"
    expected = set(plan.keys_of(chapter.number))
    assert not expected - set(listed), f"words and options with no entry: {sorted(expected - set(listed))}"
    assert not set(listed) - expected, f"keys of another chapter, or not current: {sorted(set(listed) - expected)}"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_entries_cover_each_topic_of_the_chapter_once(chapter):
    _need_written(chapter)
    listed = [i for e in plan.entries(chapter) for i in e.checklist]
    twice = sorted({i for i in listed if listed.count(i) > 1})
    assert not twice, f"topics in more than one entry: {twice}"
    gaps = {r["id"] for r in plan.checklist() if r["status"] == "gap"}
    assert not set(listed) & gaps, f"topics still marked gap in checklist.csv (in the appendix too): {set(listed) & gaps}"
    expected = {r["id"] for r in plan.methods_of(chapter.number)}
    assert set(listed) == expected, (f"missing: {sorted(expected - set(listed))}; "
                                     f"not topics of this chapter: {sorted(set(listed) - expected)}")


def _tested_source(source: str) -> bool:
    """True when the source is an example that a test already runs."""
    kind, _, key = source.partition(":")
    if kind == "help":  # tests/test_learn.py runs every example of the manual
        return key in learn.HELP_EXAMPLES
    if kind == "underneath":  # tests/test_underneath.py runs it next to the package underneath
        return key in UNDERNEATH
    if kind == "steps":  # tests/test_book.py runs the steps of the book's written chapters
        book = make_stats_book.make_book.plan
        return key in {item for c in book.CHAPTERS if c.built for p in c.programs for item in p.items}
    if kind == "case":  # validation/make_report.py runs every case
        word, _, title = key.partition("|")
        return any(c.word == word and c.title == title for c in make_stats_book.validation_cases())
    if kind == "example":  # only the line that reads a practice table (tests/test_learn.py runs get_example)
        from simplydata.data import EXAMPLES

        return key in EXAMPLES and make_stats_book.source_code(source) == f'table = sdata.get_example("{key}")'
    return False


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_code_of_an_entry_is_taken_from_a_tested_example(chapter):
    _need_written(chapter)
    for e in plan.entries(chapter):
        assert e.code, f"{e.title}: no code"
        for source in e.code:
            assert _tested_source(source), f"{e.title}: {source} is not a tested example"


def _word_functions() -> dict[str, list]:
    found: dict[str, list] = {}
    for key in learn._all_keys():
        found.setdefault(key.rpartition(".")[2], []).append(learn._function(key))
    return found


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_code_of_an_entry_uses_only_current_simplydata_words(chapter):
    _need_written(chapter)
    words = _word_functions()
    for e in plan.entries(chapter):
        tree = ast.parse(make_stats_book.entry_code(e))
        assert not [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))], e.title
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                assert node.id not in NOT_SIMPLYDATA, f"{e.title}: {node.id}"
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name):
                assert node.func.id in {"print", "range"}, f"{e.title}: {node.func.id}() is not a simplydata word"
                continue
            name = node.func.attr
            assert name in words, f"{e.title}: .{name}() is not a current simplydata word"
            assert name not in ("as_pandas", "as_numpy", "as_polars"), f"{e.title}: reads a result with {name}()"
            assert not name.startswith(("read", "open")), f"{e.title}: reads a file ({name}); use sdata.get_example"
            functions = [f for f in words[name] if f is not None]
            params = [inspect.signature(f).parameters for f in functions]
            if params and not any(p.kind == p.VAR_KEYWORD for ps in params for p in ps.values()):
                for kw in node.keywords:
                    assert kw.arg is None or any(kw.arg in ps for ps in params), \
                        f"{e.title}: {name}() has no current option {kw.arg}="
        text = make_stats_book.entry_code(e)
        for net in NETWORK:
            assert not re.search(rf"\b{net}\b", text), f"{e.title} names {net}"


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_each_entry_keeps_the_template(chapter):
    _need_written(chapter)
    assert _words(chapter.opening) >= 80, "the chapter's opening ('What this chapter is about') is missing"
    for e in plan.entries(chapter):
        assert ": " in e.title and not e.title.endswith("."), f"{e.title}: plain name first, then the textbook name"
        assert e.question.strip().endswith("?") and len(_sentences(e.question)) <= 2, e.title
        assert 100 <= _words(e.idea) <= 250, f"{e.title}: the idea has {_words(e.idea)} words (100 to 250)"
        assert 3 <= len(e.use_when) <= 5, f"{e.title}: 'Use it when' has 3 to 5 lines"
        assert 3 <= len(e.not_when) <= 6, f"{e.title}: 'Do not use it when' has 3 to 6 lines"
        for line in e.not_when:  # each names what to use instead, and its chapter
            assert re.search(r"chapter \d+|this chapter", line) and re.search(r"\w+\(|\w+=|\.\w+", line), line
        assert 100 <= _words(e.reading) <= 250, f"{e.title}: 'Reading the answer' has {_words(e.reading)} words"
        text = " ".join([e.question, e.idea, *e.use_when, *e.not_when, e.reading])
        assert 400 <= _words(text) <= 800, f"{e.title}: {_words(text)} words of text (400 to 800)"
        long = [s for s in _sentences(text) if _words(s) >= 15]
        assert len(long) <= len(_sentences(text)) / 2, f"{e.title}: most sentences have fewer than 15 words"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_each_entry_has_its_box_further_explanation(chapter):
    """Every entry explains the ideas it rests on from zero, in a box a reader who knows them can skip."""
    _need_written(chapter)
    assert "“Further explanation”" in " ".join(plan.FRONT["how"]), "How to read this book: say what the box is"
    tex = make_stats_book.TEX.read_text(encoding="utf-8")
    for n, e in enumerate(plan.entries(chapter), start=1):
        assert e.further and all(_words(p) for p in e.further), f"{e.title}: no box “Further explanation”"
        assert 80 <= _words(" ".join(e.further)) <= 400, f"{e.title}: the box has {_words(' '.join(e.further))} words"
        box = make_stats_book.further_tex(e)
        assert tex.count(box) == 1, f"{e.title}: its box is not in statistics_book.tex once"
        entry = make_stats_book._entry_tex(chapter, n, e)  # the box: after the question, before the idea
        at = entry.index(box)
        assert entry.index(r"\textbf{Your question.}") < at < entry.index(r"\textbf{The idea.}"), e.title


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_no_heading_of_an_entry_is_left_alone_at_a_page_foot(chapter):
    """\\needspace before the title (with "Your question" and the box) and before the headings of the two lists,
    and \\nopagebreak after those headings, as "What it prints" does."""
    _need_written(chapter)
    for n, e in enumerate(plan.entries(chapter), start=1):
        entry = make_stats_book._entry_tex(chapter, n, e)
        assert re.match(r"\\needspace\{\d+\\baselineskip\}\\section\{", entry), f"{e.title}: no needspace before it"
        for heading in (r"\textbf{Use it when}", r"\textbf{Do not use it when, and what to use instead}"):
            assert re.search(r"\\needspace\{\d+\\baselineskip\}\\noindent" + re.escape(heading) + r"\\nopagebreak",
                             entry), f"{e.title}: {heading} can be left alone at a page foot"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_further_explanations_are_as_easy_as_possible(chapter):
    """Short sentences (target 15 words or fewer on average, aim 12), and words, not formulas or code."""
    _need_written(chapter)
    words, long = make_stats_book.readability(make_stats_book.further_text(chapter))
    assert words <= 12, f"chapter {chapter.number}: the boxes average {words:.1f} words a sentence (aim 12 or fewer)"
    assert long <= 0.10, f"chapter {chapter.number}: {100 * long:.0f} % long words in the boxes (10 % or fewer)"
    for e in plan.entries(chapter):
        text = " ".join(e.further)
        words, _ = make_stats_book.readability(text)
        assert words <= 15, f"{e.title}: its box averages {words:.1f} words a sentence (15 or fewer)"
        longest = max((_words(s) for s in _sentences(text)), default=0)
        assert longest <= 25, f"{e.title}: a sentence of the box has {longest} words (25 or fewer)"
        assert not re.search(r"[=_^\"\\]|[\u0370-\u03ff]", text), f"{e.title}: the box holds a formula, code or Greek"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_sources_of_an_entry_are_known_references(chapter):
    _need_written(chapter)
    for e in plan.entries(chapter):
        assert 1 <= len(e.references) <= 4, e.title
        unknown = [k for k in e.references if k not in REFERENCES]
        assert not unknown, f"{e.title}: not in simplydata._method_basis.REFERENCES: {unknown}"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_a_printed_source_has_no_double_full_stop(chapter):
    """Review of chapter 17: titles that end in ".", "?" or "!" were printed with a second full stop ("research..",
    "Criterion?.", "Use R!.")."""
    _need_written(chapter)
    for n, e in enumerate(plan.entries(chapter), 1):
        sources = make_stats_book._entry_tex(chapter, n, e).split(r"\textbf{Sources.}", 1)[1]
        assert not re.search(r"[.?!]\.(\s|$)", sources), f"{e.title}: {sources}"


# Numbers a reading quotes that its own output does not print: worked out from other entries, the data or the code
# (chapter number -> entry number -> the quoted numbers). Every other decimal in a reading must be a printed number.
QUOTED_ELSEWHERE = {
    7: {2: {"0.88"},                        # Pearson's r of entry 1
        9: {"0.38", "0.44", "0.88"},        # xi with the rows in other orders (review 2026-12-15); r of entry 1
        10: {"0.5"},                        # the fewest hours in the data
        11: {"6.16"}, 12: {"6.16"},         # the least-squares slope of entry 10
        14: {"0.78", "0.76"},               # R squared and adjusted R squared of the straight line (entry 10)
        15: {"3.5"},                        # a response typed in the code
        16: {"3.0"},                        # exp(b) - 1, the yearly growth in %
        18: {"9.35"}},                      # the ED50 of chemical B, in the chart's legend
    8: {9: {"15.3"}},                       # the plain gap in low birth weight, 30/74 - 29/115 (R)
    9: {9: {"0.313", "0.587", "0.577"},     # the cluster-robust test of "hours = sleep" on the school table, and R's
                                            # p-value with 158 df: validation case "school: does an hour of study ..."
                                            # checks all three (NumPy, and R car with sandwich::vcovCL)
        17: {"0.83"}},                      # the fall of the AIC, 190.69 - 189.86, both printed in the steps
    10: {2: {"5.80"},                       # the odds ratio of ward B in entry 1, beside its risk ratio
         10: {"2.70", "13.6"}},             # the averages of the thistle counts above 0, grazed and not (meadow table)
    12: {13: {"6.28", "46.0"},              # the Satterthwaite F test of the diets (entry 12), beside Kenward-Roger
         15: {"1.65", "1.42", "1.92"}},     # the same model with within_groups="independent" (run on 2026-12-30)
    13: {9: {"2.15", "0.375"}},             # the best cut-offs written on the ROC chart
    16: {4: {"1.23", "1.43"},               # the random-effects interval of entry 3, beside the common effect
         5: {"0.472", "0.358", "0.623", "0.162"},  # REML (entry 1), beside DerSimonian-Laird
         6: {"0.358", "0.623", "0.188", "1.19", "0.36", "0.62"}},  # Hartung-Knapp (entry 1), beside the normal
    17: {18: {"0.68"}},                     # the Mantel p-value with shuffles only within sites, run in R
    19: {4: {"0.199"}},                     # Moran's I with straight lines on the degrees, worked out from the
                                            # data (test_s3c3_places.py asserts 0.19950 in
                                            # test_moran_on_the_globe_uses_great_circle_distances)
    20: {4: {"0.09", "0.04"}},              # the effects built into job_search, from its description
    21: {5: {"0.014"},                      # Pearson's p for the same two log columns (find_correlation_between
                                            # without test_method=, run 2026-12-18)
         7: {"8.67"}},                      # sigma of the model without the schools (entry 6)
}
NUMBER = re.compile(r"(?<![\w.])-?\d+\.\d+")
ABOUT = re.compile(r"about (\d+) (?:study |studies |such studies )?(?:of|in) (\d[\d,]*)")
PRINTED_ABOUT = re.compile(r"about (\d+) of (\d+) studies[^\n]*?\(p = (\d*\.\d+)\)")


@pytest.mark.parametrize("chapter", [c for c in plan.CHAPTERS if c.number >= 7], ids=lambda c: c.folder)
def test_the_numbers_a_reading_quotes_are_the_printed_ones(chapter):
    """From chapter 7 on (review of chapter 7, 2026-12-15): each decimal in a reading is a number its output prints,
    up to the rounding of both (0.50 for a printed 0.495), and each "about N of M" fits a printed p-value. Numbers
    worked out elsewhere are listed in QUOTED_ELSEWHERE. A double rounding (0.96 for 0.955, when the full value is
    0.9549) is not caught: the outputs keep only printed digits."""
    _need_written(chapter)
    for n, e in enumerate(plan.entries(chapter), 1):
        out = ROOT / "docs" / "stats_book" / make_stats_book._output_name(chapter, n)
        text = out.read_text(encoding="utf-8") if out.exists() else ""
        printed = [(float(x), len(x.split(".")[1])) for x in NUMBER.findall(text)]
        allowed = QUOTED_ELSEWHERE.get(chapter.number, {}).get(n, set())
        for quoted in NUMBER.findall(e.reading):
            if quoted in allowed:
                continue
            value, digits = float(quoted), len(quoted.split(".")[1])
            assert any(abs(p - value) <= 0.5 * 10 ** -digits + 0.5 * 10 ** -d + 1e-12 for p, d in printed), \
                f"entry {n} ({e.title}) quotes {quoted}, which its output does not print"
        p_values = [float(x) for x in re.findall(r"p = (\d*\.\d+)", text)]
        # a p-value the reading quotes from elsewhere (listed in QUOTED_ELSEWHERE) is the one its "about N of M" fits
        p_values += [float(x) for x in re.findall(r"p = (\d*\.\d+)", e.reading) if x in allowed]
        # the printout works its own "about N of M" out from the full p-value, so it is the one to quote: 0.21450 is
        # printed as "p = 0.215" and "about 21 of 100", and the reading said 22 (final check, 2026-12-30)
        counted = {float(p): (times, out_of) for times, out_of, p in PRINTED_ABOUT.findall(text)}
        for times, out_of in ABOUT.findall(e.reading):
            out_of = out_of.replace(",", "")
            fits = [p for p in p_values if (counted[p] == (times, out_of) if counted.get(p, ("", ""))[1] == out_of
                                            else round(p * int(out_of)) == int(times))]
            assert fits, f"entry {n} ({e.title}): \"about {times} of {out_of}\" fits none of the p-values {p_values}"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_the_terms_of_an_entry_are_in_the_glossary(chapter):
    _need_written(chapter)
    for e in plan.entries(chapter):
        unknown = [t for t in e.terms if t not in glossary.TERMS]
        assert not unknown, f"{e.title}: terms not in docs/stats_book/glossary.py: {unknown}"


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_each_key_of_an_entry_has_its_underneath_line(chapter):
    _need_written(chapter)
    without = [k for e in plan.entries(chapter) for k in e.keys if k not in UNDERNEATH]
    if without:  # not a failure: the manual's GROUP_UNDERNEATH names the package of these
        warnings.warn(f"chapter {chapter.number}: keys with no UNDERNEATH entry: {without}", stacklevel=1)
    for e in plan.entries(chapter):
        lines = make_stats_book._underneath_lines(e)
        assert len(lines) == sum(k in UNDERNEATH for k in e.keys) + sum(k in BASIS for k in e.keys), e.title


# ---------------------------------------------------------------- the glossary
def test_each_glossary_term_is_plain_and_has_a_chapter():
    for name, term in glossary.TERMS.items():
        assert 1 <= len(_sentences(term.plain)) <= 2 and term.plain.endswith("."), name
        assert 1 <= term.chapter <= 21, name


@pytest.mark.parametrize("name", [t for t, g in glossary.TERMS.items() if g.textbook])
def test_a_textbook_name_is_paired_once_with_its_everyday_name(name):
    term = glossary.TERMS[name]
    chapter = plan.chapter(term.chapter)
    _need_written(chapter)
    text = "\n".join(make_stats_book.chapter_text(c) for c in plan.CHAPTERS if c.built)
    found = [s for s in _sentences(text) if term.textbook in s]
    assert len(found) == 1, f'"{term.textbook}" is named {len(found)} times in the written chapters (once)'
    assert name in found[0], f'"{term.textbook}" is not next to "{name}": {found[0]}'


# ---------------------------------------------------------------- the builder and the book
def test_the_builder_and_the_plan_use_no_network():
    files = [ROOT / "docs" / "make_stats_book.py", *sorted((ROOT / "docs" / "stats_book").glob("*.py"))]
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) else [])
                assert not any(n and n.split(".")[0] in NETWORK for n in names), f"{path.name} imports {names}"


def test_the_plain_english_measure():
    assert make_stats_book.readability("The cat sat. It was happy.") == (3.0, 0.0)
    words, long = make_stats_book.readability("Statistics is a discipline.")
    assert words == 4 and long == 0.5


def test_the_book_says_how_far_it_is_from_plan_py(monkeypatch):
    """The title page and the start of "How to read this book" say which chapters are written, counted from plan.py."""
    built = [c.number for c in plan.CHAPTERS if c.built]
    note = make_stats_book.progress_note()
    if len(built) == len(plan.CHAPTERS):
        assert note == (f"All {len(plan.CHAPTERS)} chapters are written. New methods are added to their chapters as "
                        "simplydata gains them."), note
    else:
        assert note.endswith("New chapters are added one at a time.")
        assert f"of {len(plan.CHAPTERS)}" in note
    if built == list(range(1, len(built) + 1)) and 1 < len(built) < len(plan.CHAPTERS):
        assert note.startswith(f"Chapters 1–{len(built)} of {len(plan.CHAPTERS)} are written."), note
    tex = make_stats_book.make()
    assert tex.count(make_stats_book.esc(note)) == 2, "the note is on the title page and in 'How to read this book'"
    if len(built) == len(plan.CHAPTERS):
        assert "New chapters are added one at a time" not in tex and "The chapters come one at a time" not in tex
    # the other forms: one chapter, chapters in a row, chapters not in a row, none
    total = len(plan.CHAPTERS)
    for numbers, start in (([1], f"Chapter 1 of {total} is written."),
                           ([1, 2, 3], f"Chapters 1–3 of {total} are written."),
                           ([1, 2, 4], f"Chapters 1, 2 and 4 of {total} are written."),
                           ([], f"No chapter of the {total} is written yet.")):
        chapters = [c._replace(built=c.number in numbers) for c in plan.CHAPTERS]
        monkeypatch.setattr(plan, "CHAPTERS", chapters)
        assert make_stats_book.progress_note().startswith(start), make_stats_book.progress_note()
        assert make_stats_book.progress_note().endswith("New chapters are added one at a time.")
    # every chapter written: the note says so, and no longer that chapters are added one at a time
    monkeypatch.setattr(plan, "CHAPTERS", [c._replace(built=True) for c in chapters])
    assert make_stats_book.progress_note() == (f"All {total} chapters are written. New methods are added to their "
                                               "chapters as simplydata gains them.")


def test_stats_book_tex_is_up_to_date():
    written = make_stats_book.TEX.read_text(encoding="utf-8")
    assert written == make_stats_book.make(), \
        "docs/stats_book/statistics_book.tex is out of date: run python docs/make_stats_book.py --tex"
    assert make_stats_book.esc(plan.TITLE) in written


def test_the_figures_of_an_entry_follow_the_order_of_its_code():
    """The text reads the charts in the order the code saves them, so the book shows them in that order too."""
    tex = make_stats_book.TEX.read_text(encoding="utf-8")
    for chapter in (c for c in plan.CHAPTERS if c.built):
        for n, e in enumerate(plan.entries(chapter), 1):
            saved = re.findall(r'save\("([^".]+)\.', make_stats_book.entry_code(e))
            shown = re.findall(re.escape(f"figures/{chapter.folder}_entry{n:02d}_") + r"([^}.]+)\.pdf", tex)
            assert set(shown) <= set(saved), f"{e.title}: a figure the code does not save: {shown}"
            assert shown == sorted(shown, key=saved.index), f"{e.title}: figures {shown}, code saves {saved}"


# ---------------------------------------------------------------- the final check of the book (2026-12-30)
def _all_entries() -> list[tuple]:
    return [(c, n, e) for c in plan.CHAPTERS if c.built for n, e in enumerate(plan.entries(c), 1)]


def _printed(chapter: plan.Chapter, n: int) -> str:
    path = make_stats_book.BOOK / make_stats_book._output_name(chapter, n)
    return path.read_text(encoding="utf-8") if path.exists() else ""


# "In 1994", "April 2025": a capital letter and a year, but not a work
NOT_A_WORK = {"In", "With", "Of", "From", "Before", "Since", "At", "The", "CI", "January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"}
# statsmodels names a report of 2002 that is no longer at its address; the entry lists the paper it became (2005)
PUBLISHED_LATER = {"9.10 Guo 2002": "guo2005"}
FULL_NAME = {"EMA": "European Medicines Agency"}


def test_every_work_an_entry_names_has_its_full_reference_in_its_sources():
    """17 works named as "Woolf 1955" in "Why simplydata chose this" had no full reference anywhere in the book."""
    name = r"[A-Z][^\W\d_]+(?:['’-][A-Z][^\W\d_]+)*"
    cited = re.compile(rf"\b({name})(?:(?:, and |, & |, | and | & )(?:(?:van|de|der|den|von) )*(?:{name} )?{name})*(?: et al\.)?"
                       r"(?:['’]s?)? \(?((?:1[89]|20)\d\d)\b")
    missing = []
    for c, n, e in _all_entries():
        words = [e.question, e.idea, *e.use_when, *e.not_when, e.reading, *e.further, _printed(c, n),
                 *(f"{BASIS[k].default} {BASIS[k].why}" for k in e.keys if k in BASIS)]
        sources = make_stats_book._entry_tex(c, n, e).split(r"\textbf{Sources.}", 1)[1]
        listed = [r.text for r in REFERENCES.values() if make_stats_book.esc(make_stats_book.source_text(r.text))
                  in sources]
        for author, year in cited.findall("\n".join(words)):
            if author not in NOT_A_WORK and not any(FULL_NAME.get(author, author) in t.split("(")[0] and f"({year}" in t for t in listed):
                where = f"{c.number}.{n} {author} {year}"
                if PUBLISHED_LATER.get(where) not in e.references:
                    missing.append(where)
    assert not missing, f"named, but not in the Sources of the entry: {sorted(set(missing))}"


def test_no_work_note_of_the_makers_is_in_the_book():
    tex = make_stats_book.make()
    assert "fix batch" not in tex
    assert "Channing House: equal" not in tex


def test_no_number_of_the_book_can_break_at_its_decimal_point():
    """Code may break after a dot or a comma, and "-6.8" was cut into "-6." and "8" at the end of a line."""
    found = re.findall(r"\S*\d[.,]\\allowbreak\{\}\d\S*", make_stats_book.make())
    assert not found, found[:5]


def test_an_adjusted_p_value_is_explained_for_all_the_pairs_together():
    """0.056 after Holm's method is 3 times the p-value of North against South alone (0.0186): "in about 6 studies of
    100" is true of any of the 3 pairs, not of that one pair."""
    wrong = []
    for c, n, e in _all_entries():
        if "adjusted p" not in _printed(c, n):
            continue
        # a p-value that is not adjusted has its own "about N of M" in the printout
        printed = {about[:2] for about in PRINTED_ABOUT.findall(_printed(c, n))}
        for s in _sentences(e.reading):
            if printed & set(ABOUT.findall(s)):
                continue
            if re.search(r"stud(?:y|ies) (?:of|in) \d|\d+ (?:studies|in 1000)", s) and not re.search(
                    r"pairs|comparisons|(?:the|all) (?:\w+ )?(?:subjects|weeks|fields|groups|classes)", s):
                wrong.append(f"{c.number}.{n}: {s}")
    assert not wrong, "\n".join(wrong)


# the words and options that compare matched columns, or allow for rows of the same people
MATCHED = re.compile(r"compare_before_and_after|matched_by=|compare_matched_columns|grouped_by=|"
                     r"not in simplydata|needs its own plan|add_distance|use_survey_design")


def test_every_signpost_for_paired_rows_names_a_word_for_paired_rows():
    """"The counts then need a paired test; see table.compare_counts_of" sent the reader to the test of separate rows."""
    paired = re.compile(r"rows come in pairs|asked twice|(?:measured|counted|answer) twice", re.IGNORECASE)
    wrong = [f"{c.number}.{n}: {line}" for c, n, e in _all_entries() for line in e.not_when
             if paired.search(line) and not MATCHED.search(line)]
    assert not wrong, "\n".join(wrong)


def test_the_note_about_lesson_14_is_explained_where_it_is_printed():
    """The book has no lessons: the note means a lesson of simplydata itself."""
    for c, n, e in _all_entries():
        for number in set(re.findall(r"\(see lesson (\d+)\)", _printed(c, n))):
            assert f"sdata.show_lesson({number})" in e.reading, f"{c.number}.{n} ({e.title})"


def test_the_way_out_of_the_first_two_group_example_works_on_its_table(capsys):
    """Entry 4.1 tests 180 pupils of 12 schools as separate rows; its advice for such rows stopped with an error."""
    from simplydata import get_example

    entry = plan.entries(plan.chapter(4))[0]
    advice = next(line for line in entry.not_when if "same school" in line)
    assert "grouped_by= in table.explain" in advice and "12 schools" in entry.idea
    get_example("school").explain("marks", using=["breakfast"], grouped_by="school")
    out = capsys.readouterr().out
    numbers = re.search(r"gap of ([\d.]+) marks \(95 % CI ([\d.]+) to ([\d.]+), p = ([\d.]+)\)", advice).groups()
    assert re.search(r'"marks" is {} higher \(95 % CI {} to {}\).*p = {}\)'.format(*map(re.escape, numbers)), out)


def test_a_picture_with_panels_side_by_side_gets_the_width_of_the_page():
    tex = make_stats_book.make()
    for wide in ("ch09_checking_models_entry02_bends_in_each_column", "ch09_checking_models_entry01_model_checks"):
        assert re.search(r"\[width=\\textwidth,[^]]*\]\{figures/" + wide, tex), wide
    assert re.search(r"\[width=0\.62\\textwidth,[^]]*\]\{figures/ch01_describing_data_entry17_draw_histogram", tex)


def test_a_p_value_is_never_called_the_chance_of_chance():
    """A p-value is worked out as if chance alone were at work, so it cannot be how likely chance is (Greenland et al.
    2016, misinterpretation 2)."""
    for c, n, e in _all_entries():
        text = " ".join([e.idea, e.reading, *e.further])
        assert not re.search(r"how likely (?:pure |mere )?(?:chance|luck) is", text), f"{c.number}.{n}"


def test_a_pointer_to_an_outcome_names_the_chapter_that_teaches_it():
    """Chapter 12 sent readers to chapter 9 for models of yes or no, counts and ordered groups; they are in chapter 10."""
    taught: dict[str, set[int]] = {}
    for c, _, e in _all_entries():
        for key in e.keys:
            for outcome in re.findall(r'outcome="([^"]+)"', key):
                taught.setdefault(outcome, set()).add(c.number)
    pointer = re.compile(r'outcome="([^"]+)"[^.()]*\(chapter (\d+)\)')
    wrong = [f"{c.number}.{n}: outcome={o!r} (chapter {k})" for c, n, e in _all_entries()
             for text in (e.idea, e.reading, *e.use_when, *e.not_when) for o, k in pointer.findall(text)
             if o in taught and int(k) not in taught[o]]
    assert not wrong, wrong
    twelve = " ".join(e.idea for e in plan.entries(plan.chapter(12)))
    assert not re.search(r"Chapter 9 (?:explained|showed)|chapter 8 or 9", twelve)


def test_shares_of_deaths_are_compared_only_with_a_word_on_follow_up():
    """14.11 compares the shares of deaths in "trial", where 61 of 120 patients were last seen alive at different times."""
    from simplydata import get_example

    trial = get_example("trial").as_pandas()
    assert trial.loc[trial["died"] == "no", "days"].nunique() > 1
    entry = next(e for _, _, e in _all_entries() if "table.compare_risks same_within=, not_higher=" in e.keys)
    assert "followed equally long" in entry.reading and "table.explain_survival (chapter 11)" in entry.reading
    assert "favour the new medicine" not in entry.reading
    assert any("different lengths of time" in line for line in entry.not_when)


def test_the_rats_got_the_treatments_of_the_published_study():
    """Sokal and Rohlf's rats (R asbio, data set rat): a control, compound 217, and compound 217 with sugar. The book
    said "glucose" and "glucose and fructose", which were never given."""
    entry = next(e for _, _, e in _all_entries() if "table.compare_averages_of grouped_by=" in e.keys)
    data = (ROOT / "validation" / "data" / "rat_glycogen.csv").read_text(encoding="utf-8")
    for text in (make_stats_book.entry_code(entry), data, " ".join([entry.idea, entry.reading]),
                 _printed(plan.chapter(12), 20)):
        assert "compound 217" in text and "glucose" not in text


def test_the_opening_of_chapter_20_counts_its_entries_right():
    """The opening said that the third entry asks how a cause works; the third is exact matching, the fourth mediation."""
    c = plan.chapter(20)
    titles = [e.title for e in plan.entries(c)]
    assert "weighting" in titles[0] and "matching" in titles[1] and "matching" in titles[2] and "mediation" in titles[3]
    assert "The fourth entry asks how a cause works" in c.opening
    missing = [r["topic"] for r in plan.appendix() if r["chapter"] == 20]
    assert len(missing) == 7 and "Seven more methods" in c.opening  # one topic holds two methods, and one is named apart


def test_the_glossary_is_in_one_alphabet():
    names = re.findall(r"\\item\[(.+?)\] ", make_stats_book._glossary())
    plain = [n.replace("\\", "").lower() for n in sorted(glossary.TERMS, key=str.lower)]
    assert len(names) == len(plain)
    assert [n[0].lower() for n in names if n[0].isalpha()] == [n[0] for n in plain if n[0].isalpha()]


def test_underneath_credits_a_library_with_its_own_calls():
    tex = make_stats_book.make()
    wrong = re.findall(r"Underneath\.\}[^\n]*?: (?:SciPy|statsmodels) \\code\{(?:loc|astype|to\\_)[^\n]{0,60}", tex)
    assert not wrong, wrong[:3]
    assert "As table.forecast. As table.forecast." not in tex.replace(r"\allowbreak{}", "").replace(r"\code{", "")


def test_a_report_sentence_keeps_the_warning_of_its_reading():
    """17.17 says that the shuffles ignore the four sites, so its report must not give their p-value as it stands."""
    entry = next(e for _, _, e in _all_entries() if e.title.startswith("How much number columns explain of the make-up"))
    report = entry.reading.split("In a report", 1)[1]
    assert "four sites" in report and "p = 0.001" not in report


def test_the_seasonal_trend_test_names_both_kinds_of_independence():
    """R trend::smk.test() adds up the variances of the months, so the months of one year must be independent too: with
    a correlation of 0.5 from month to month and no trend, about 22 of 100 series got p < 0.05."""
    c = plan.chapter(18)
    n, entry = next((n, e) for n, e in enumerate(plan.entries(c), 1) if "table.find_trend_of" in e.keys)
    assert "within a cycle and from one cycle to the next (not checked)" in _printed(c, n)
    assert "from month to month and from year to year" in entry.reading


@pytest.mark.parametrize("chapter", plan.CHAPTERS, ids=lambda c: c.folder)
def test_an_entry_says_first_that_its_practice_table_is_made_up(chapter):
    """16.7 said that "the vaccine cut the risk by about 15 %" of made-up trials, and nothing in the entry said so."""
    from simplydata.data import EXAMPLES

    _need_written(chapter)
    for n, e in enumerate(plan.entries(chapter), 1):
        start = make_stats_book._entry_tex(chapter, n, e).split(r"\textbf{The idea.}")[0].split(r"\begin{furtherbox}")[0]
        for name in set(re.findall(r'get_example\("(\w+)"\)', make_stats_book.entry_code(e))):
            if re.search("made[- ]up", str(EXAMPLES[name]), flags=re.IGNORECASE):
                line = start.partition(r"\textbf{The data.}")[2].replace(r"\allowbreak{}", "")
                # the words about this table only: up to the name of the next one
                about = line.partition(make_stats_book.esc(name) + r"\textquotedbl{}}")[2].split(r"\code{")[0]
                assert re.search("made[- ]up", about, flags=re.IGNORECASE), \
                    f"{chapter.number}.{n} ({e.title}): say that {name} is made up"


def test_a_finding_about_a_real_thing_is_told_as_made_up():
    """A real vaccine, passive smoking, medicines and a school study: the sentences themselves say it, too."""
    sentences = [(16, "cut the risk by about 15 %"), (16, "helps on average, but"), (16, "37 made-up studies"),
                 (14, "for the AUC, the two"), (12, "count as bioequivalent"), (15, "award score about 10 points lower"),
                 (10, "table of 8 pairs, each a case")]
    for number, finding in sentences:
        found = [s for e in plan.entries(plan.chapter(number)) for s in _sentences(e.reading) if finding in s]
        assert found and all("made-up" in s for s in found), (number, finding)
