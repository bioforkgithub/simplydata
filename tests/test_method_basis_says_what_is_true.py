"""What "How simplydata chooses methods" says is true: labels, defaults, references and plain wording.

tests/test_method_basis.py checks that every choice has an entry; these tests check the entries against the
packages and against each other (check of the manual, 2026-12-30).
"""

from __future__ import annotations

import importlib.util
import inspect
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata._method_basis import BASIS, EVIDENCE, PRINCIPLES, REFERENCES

ROOT = Path(__file__).resolve().parents[1]


def _intro():
    spec = importlib.util.spec_from_file_location("make_method_basis", ROOT / "docs" / "make_method_basis.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return " ".join(module.INTRO.split())


def _texts(basis):
    return (basis.default, basis.alternatives, basis.why, basis.checks)


# ---- a default without an option

def test_the_principles_do_not_promise_an_option_for_every_default():
    without = [k for k, b in BASIS.items() if re.search(r"\bno option changes\b|There is no option", " ".join(_texts(b)))]
    assert without, "no entry says that it has no option: then the promise could stand again"
    for text in (PRINCIPLES["P5"], EVIDENCE["starting value"], _intro()):
        assert "every default can be changed" not in text.replace("nearly every default can be changed", "")
        assert "each changed with the option named" not in text
    assert "where it cannot" in PRINCIPLES["P5"]


# ---- "convention" means: the package named does this

def _package_defaults():
    import scipy.signal
    import sympy
    from statsmodels.discrete.count_model import ZeroInflatedGeneralizedPoisson
    from statsmodels.stats import oneway, proportion

    return [
        ('table.explain outcome="counts with many zeros and any spread"', ZeroInflatedGeneralizedPoisson.__init__, "p", 1),
        ('table.compare_percent_to p_value_by="formula"', proportion.proportions_ztest, "prop_var", "against"),
        ("table.compare_averages_of same_within= (3 groups)", oneway.equivalence_oneway, "margin_type", "wellek"),
        ("table.turn_into_dates", pd.to_datetime, "dayfirst", True),
        ("f.find_limit_as", sympy.limit, "dir", "+-"),
        ("nums.keep_each_frequency_that with_least_delay=", scipy.signal.minimum_phase, "half", False),
        ("f.find_wronskian whole_numbers_only=", sympy.casoratian, "zero", False),
    ]


@pytest.mark.parametrize("row", range(7))
def test_a_default_unlike_the_packages_own_is_not_called_its_convention(row):
    key, function, setting, ours = _package_defaults()[row]
    assert inspect.signature(function).parameters[setting].default != ours
    assert BASIS[key].evidence != "convention", f"{key}: {setting}={ours!r} is not the default of the package"


@pytest.mark.parametrize("key", ["table.add_rolling_column", 'table.add_rolling_column show="slope"'])
def test_a_window_no_package_gives_is_simplydatas_own_choice(key):
    assert inspect.signature(pd.Series.rolling).parameters["window"].default is inspect.Parameter.empty
    assert "simplydata's own" in BASIS[key].why
    assert (BASIS[key].evidence, BASIS[key].principle) == ("starting value", "P5")


def test_an_entry_that_calls_the_packages_default_another_one_is_not_a_convention():
    wrong = [k for k, b in BASIS.items() if b.evidence == "convention" and "its own default is" in b.default + b.why]
    assert not wrong, wrong


def test_a_convention_names_its_package_another_word_or_a_source():
    named = re.compile(r"\bR\b|::|SciPy|pandas|Polars|NumPy|statsmodels|matplotlib|seaborn|SymPy|Python|MATLAB|DuckDB|"
                       r"vegan|emmeans|Qhull|G\*Power|drc|pscl|nlme", re.I)
    wrong = [k for k, b in BASIS.items() if b.evidence == "convention" and not b.references
             and not named.search(b.default + b.why) and not re.search(r"\b[Aa]s (table|sdata|numbers|nums|grid|chart)\b|"
                                                                       r"[Aa]s (find|show|keep)_|poles? ", b.default + b.why)]
    assert not wrong, f"these are simplydata's own choices: {wrong}"


# ---- the default, not the value of an example

def test_the_window_and_the_spread_power_are_the_defaults_of_the_code():
    from simplydata.table.columns import ROLLING_WINDOW_DEFAULT

    said = f"{ROLLING_WINDOW_DEFAULT} rows"
    assert said in BASIS["table.add_rolling_column"].default
    assert said in BASIS['table.add_rolling_column show="slope"'].default
    assert "50" not in BASIS['table.add_rolling_column show="slope"'].default
    assert BASIS["table.explain spread_power="].default.startswith("spread_power=2")


# ---- "always converges"

def test_modified_poisson_is_not_said_to_always_converge():
    from simplydata.table import models_extra

    assert not [k for k, b in BASIS.items() if "always converge" in b.why]
    x = np.repeat([1.0, 0.0], 20)  # every row of the first group says yes: the log-binomial chance reaches 1
    y = np.concatenate([np.ones(20), np.tile([1.0, 0.0], 10)])
    with pytest.raises(sdata.SimplydataError) as stop:
        models_extra.fit_risk_ratios(np.column_stack([np.ones(40), x]), y, "log-binomial")
    assert "always converges" not in str(stop.value)
    assert "rarely fails to converge" in str(stop.value)


# ---- references and pointers

def test_the_pointer_to_the_review_names_the_file_that_holds_it():
    assert "How the defaults were reviewed" in _intro()
    assert "docs/how_simplydata_chooses.md" in PRINCIPLES["P5"]


CITED = re.compile(r"\b([A-ZÅÖØ][\w'’-]+?)(?:'s|’s)?(?:(?:,| et al\.| &| and)[^.;()]{0,60}?)? \(?((?:1[89]|20)\d\d[a-z]?)\b")
NOT_AN_AUTHOR = {"SPSS", "January", "December", "April", "above", "below"}


def test_every_work_named_in_a_reason_is_in_its_references():
    wrong = []
    for key, b in BASIS.items():
        cited = " | ".join(REFERENCES[r].short + " " + REFERENCES[r].text for r in b.references)
        for text in (b.default, b.why):
            for name, year in CITED.findall(text):
                if name not in NOT_AN_AUTHOR and not (name.rstrip("'") in cited and year[:4] in cited):
                    wrong.append((key, name, year))
    assert not wrong, wrong


# works that describe a package or a standard the entry already names in words
OF_A_PACKAGE = {"meurer2017", "virtanen2020", "emmeans", "viechtbauer2010", "bates2015", "faul2009", "gpower_manual",
                "ho2011", "greifer2026", "lumley2004", "delignette2015", "venables2002", "cochrane10", "gum2008", "fpp3",
                "powersurvepi"}


def test_every_reference_of_an_entry_is_named_in_it():
    wrong = []
    for key, b in BASIS.items():
        text = " ".join(_texts(b))
        if re.search(r"\bAs [a-z]+\.\w+|\bAs find_|\bAs the ", text):  # the reason stands at the word it points to
            continue
        for r in b.references:
            short = REFERENCES[r].short
            if r not in OF_A_PACKAGE and not re.match(r"statsmodels|SciPy|R ", short) \
                    and re.split(r"[ ,]", short)[0] not in text:
                wrong.append((key, short))
    assert not wrong, wrong


def test_two_works_of_the_same_authors_and_year_both_carry_a_letter():
    shorts = [r.short for r in REFERENCES.values()]
    lettered = {s[:-1] for s in shorts if re.search(r"\d{4}[a-z]$", s)}
    assert not lettered & set(shorts), "give both a letter (a, b)"
    b = BASIS["table.explain table_of_tests="]
    assert "Yates 1934b" in b.why and "yates1934unequal" in b.references


# ---- notes for the makers

NOTES = {
    "a comparison with an earlier version": re.compile(r"same as before|, as before|as before\."),
    "a bare date of our own work": re.compile(r"(?:study|comparison|review),? (?:of )?\(?20\d\d-\d\d-\d\d|20\d\d-\d\d-\d\d study"),
    "the number of a design note": re.compile(r"\([A-Z]\d{1,2}\)"),
    "words cut short": re.compile(r"GB a word"),
}


@pytest.mark.parametrize("what", list(NOTES))
def test_no_note_of_the_makers_is_left_in_an_entry(what):
    found = [(k, NOTES[what].search(t).group(0)) for k, b in BASIS.items() for t in _texts(b) if NOTES[what].search(t)]
    assert not found, found


def test_an_entry_does_not_claim_that_nothing_was_published():
    claim = re.compile(r"no (?:published )?(?:study|comparison|rule) fixes", re.I)
    wrong = [k for k, b in BASIS.items() if any(claim.search(t) for t in _texts(b))]
    assert not wrong and not claim.search(EVIDENCE["starting value"]), wrong


def test_every_entry_gives_a_reason_of_its_own():
    wrong = [k for k, b in BASIS.items() if "The parent's own method and settings" in b.why]
    assert not wrong, f"{len(wrong)} entries: {wrong}"
