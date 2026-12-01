"""Every word runs through the friendly decorator: it gives the did-you-mean messages, the other names of options,
the undo reminder, the repeated-rows note and the survey-design guard. A word that loses it does all of these
silently wrong (count_each lost it when a helper was put between @friendly and its def, and under a survey design
it then counted the sample's rows without a word, instead of pointing to the weighted count_rows)."""

from __future__ import annotations

import simplydata as sdata
from simplydata import learn

KINDS = {"table": lambda: type(sdata.get_example("marks")), "nums": lambda: type(sdata.number_list(1, 2, 3)),
         "grid": lambda: type(sdata.number_grid([[1, 2], [3, 4]])),
         "chart": lambda: type(sdata.get_example("marks").start_chart())}


def _friendly(function) -> bool:
    """friendly marks what it wraps (_option_pointers); other wrappers (the citation list) and a word that hands
    its work to another word (__wrapped__ set on purpose) are followed down to it."""
    seen = 0
    while function is not None and seen < 10:
        if hasattr(function, "_option_pointers"):
            return True
        function, seen = getattr(function, "__wrapped__", None), seen + 1
    return False


def test_every_method_word_runs_through_friendly():
    classes = {kind: make() for kind, make in KINDS.items()}
    words = [k for _, keys in learn.GROUPS for k in keys if learn._kind(k) != "option"]
    missing, checked = [], 0
    for key in words:
        name = key.split(".")[-1]
        for kind, cls in classes.items():
            if not (key.startswith(kind + ".") or "." not in key):
                continue
            function = getattr(cls, name, None)
            if callable(function):
                checked += 1
                if not _friendly(function):
                    missing.append(f"{kind}.{name}")
    assert checked > 500, checked
    assert not missing, missing


def test_count_each_keeps_the_survey_guard():
    import pytest
    from simplydata._errors import SimplydataError

    table = sdata.get_example("marks")
    table.__dict__["_survey"] = {"said": "weights from \"w\""}  # the design as use_survey_design sets it (no R needed)
    with pytest.raises(SimplydataError, match="count_rows"):
        table.count_each("subject")
