"""statsmodels close-out (2026-12-05): the last pointer-counted names, and pointers for the names left out on purpose.

- fstat_to_wellek and add_trend: words already give their result (compare_averages_of(same_within=) with 3 or more
  groups gives Wellek's psi squared from the F statistic; add_row_number_column then change_column gives the trend
  1, 2, 3 ...), so sdata.help leads with the word and keeps the statsmodels call after it. Before, both pointers began
  with table.as_pandas() (the word-first tests failed).
- MI, block_jackknife, confint_quantile_poisson, tolerance_int_poisson and nonequivalence_poisson_2indep (the proposal
  of 2026-12-02, "left out on purpose": partly covered and not proposed) had no pointer; sdata.help said simplydata
  had no word called that. Each now hands over with the exact statsmodels call, and the call runs.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata._other_names import OTHER_NAMES


def _said(name, capsys):
    sdata.help(name)
    return " ".join(capsys.readouterr().out.split())


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


# ---------------------------------------------------------------- the word comes first
WORD_FIRST = [
    ("fstat_to_wellek", 'table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5)'),
    ("add_trend", 'table.add_row_number_column("trend", for_each_group_in="museum", sorted_by="month")'
                  '.change_column("trend", "trend + 1")'),
]


@pytest.mark.parametrize("name, word", WORD_FIRST)
def test_the_word_comes_before_the_hand_over(name, word, capsys):
    assert OTHER_NAMES["table"][name].startswith(word), OTHER_NAMES["table"][name]
    text = _said(name, capsys)
    after = text.split("In simplydata this is ", 1)[1]
    assert after.startswith(word), after
    assert after.index("table.as_pandas()") > len(word), after  # the statsmodels call stays, after the word


@pytest.mark.parametrize("fast", [False, True])
def test_the_wellek_effect_size_is_statsmodels_fstat_to_wellek(fast):
    from statsmodels.stats.oneway import fstat_to_wellek

    table, frame = _example("school", fast)
    with sdata.hide_answer_lines():
        row = table.compare_averages_of("marks", for_each_group_in="class", same_within=0.5).as_pandas().iloc[0]
    used = frame.dropna(subset=["marks", "class"])
    groups = used["class"].nunique()
    assert row["effect size name"] == "Wellek's psi squared"
    expected = float(fstat_to_wellek(row["statistic"], groups, len(used) / groups))
    assert row["effect size"] == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("fast", [False, True])
def test_the_add_trend_chain_gives_statsmodels_add_trend(fast):
    import statsmodels.api as sm

    table, frame = _example("visitors", fast)
    with sdata.hide_answer_lines():
        table.add_row_number_column("trend", for_each_group_in="museum", sorted_by="month").change_column(
            "trend", "trend + 1").add_column("trend_squared", "trend ** 2")
    got = table.as_pandas()
    for museum, rows in frame.groupby("museum", sort=False):
        expected = sm.tsa.add_trend(rows.sort_values("month")[["visitors"]], trend="ctt")
        mine = got[got["museum"] == museum].sort_values("month")
        assert np.array_equal(mine["trend"].to_numpy(float), expected["trend"].to_numpy())
        assert np.array_equal(mine["trend_squared"].to_numpy(float), expected["trend_squared"].to_numpy())


# ---------------------------------------------------------------- the names left out on purpose
LEFT_OUT = ["MI", "block_jackknife", "confint_quantile_poisson", "tolerance_int_poisson",
            "nonequivalence_poisson_2indep"]


@pytest.mark.parametrize("name", LEFT_OUT)
def test_the_names_left_out_on_purpose_hand_over_with_the_call(name, capsys):
    text = _said(name, capsys)
    assert "is a name from other tools" in text, text
    assert "table.as_pandas() hands the table to pandas" in text, text
    assert f"sm.{'tsa.' if name == 'block_jackknife' else '' if name == 'MI' else 'stats.'}{name}(" in text, text


def test_the_left_out_calls_run_in_statsmodels():
    import statsmodels.api as sm

    rng = np.random.default_rng(1)
    df = pd.DataFrame({"marks": rng.normal(50, 10, 60), "hours": rng.normal(5, 1, 60), "sleep": rng.normal(8, 1, 60)})
    df.loc[::7, "hours"] = np.nan
    fit = sm.MI(sm.BayesGaussMI(df[["marks", "hours", "sleep"]]), sm.OLS, model_args_fn=lambda d: [d],
                formula="marks ~ hours + sleep", nrep=3, burn=2).fit()
    assert len(fit.params) == 3
    sea = pd.DataFrame({"sea_level": rng.normal(0, 1, 50)})
    result = sm.tsa.block_jackknife(sea["sea_level"].values, np.mean, n_blocks=10)
    assert np.isfinite(result.se)
    rates = pd.DataFrame({"infections": [12, 18], "patient_days": [400, 600]})
    low, high = sm.stats.confint_quantile_poisson(rates["infections"].sum(), rates["patient_days"].sum(), 0.95,
                                                method="exact-c")
    assert low <= high
    low, high = sm.stats.tolerance_int_poisson(rates["infections"].sum(), rates["patient_days"].sum(), prob=0.95,
                                             method="exact-c")
    assert low <= high
    assert 0 <= sm.stats.nonequivalence_poisson_2indep(30, 1000, 20, 1000, 0.8, 1.25).pvalue <= 1
