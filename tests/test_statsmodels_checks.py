"""The owner's four checks on the statsmodels words of batches 1-5 (2026-12-03): chain sweep, reflexes, the
statsmodels walk-through and the real-program replay. Each test here failed before its fix.

- the KernelCensoredReg hand-over writes a call that runs in statsmodels 0.15 (one x column stops there);
- rows_ahead= takes a list, as its opposite rows_back= does (one column for each number);
- R names a statsmodels user types (ad.test, glm.nb, ca.jo, mauchly.test) and the guesses a programmer makes from
  the job (fit_kernel_density_to, add_lagged_column ...) lead to the word;
- the "leave out ..." refusals of the new routes end with a call to copy, written with the user's own columns, that
  runs.
"""
import re

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError
from simplydata._other_names import OTHER_NAMES

ENGINES = [False, True]


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


# ---------------------------------------------------------------- the KernelCensoredReg hand-over runs
def test_kernel_censored_reg_hand_over_call_runs_in_statsmodels():
    import statsmodels.api as sm

    text = OTHER_NAMES["table"]["KernelCensoredReg"]
    start = text.index("sm.nonparametric.KernelCensoredReg(")
    call = text[start:text.index(".fit()", start) + len(".fit()")]
    _, df = _example("trial")
    fitted = eval(call, {"sm": sm, "df": df})  # the call as the pointer writes it
    assert len(np.asarray(fitted[0])) == len(df)
    assert "add_smoothed_column(" in text and 'test_method="kernel"' in text


# ---------------------------------------------------------------- rows_ahead= takes a list, as rows_back= does
@pytest.mark.parametrize("fast", ENGINES)
def test_rows_ahead_list_gives_one_column_for_each_number(fast, capsys):
    table, frame = _example("visitors", fast)
    got = table.add_previous_value_column("next", from_column="visitors", rows_ahead=[1, 2],
                                          for_each_group_in="museum", sorted_by="month").as_pandas()
    want = frame.sort_values(["museum", "month"], kind="stable")
    for k in (1, 2):
        one = table.add_previous_value_column(f"one_{k}", from_column="visitors", rows_ahead=k,
                                              for_each_group_in="museum", sorted_by="month").as_pandas()
        assert got[f"next_{k}"].tolist() == pytest.approx(one[f"one_{k}"].tolist(), nan_ok=True)
        shifted = want.groupby("museum")["visitors"].shift(-k)
        assert got.loc[shifted.index, f"next_{k}"].astype(float).tolist() == pytest.approx(
            shifted.astype(float).tolist(), nan_ok=True)
    assert '"next_1" and "next_2" are visitors from 1 and 2 rows after' in " ".join(capsys.readouterr().out.split())


def test_rows_ahead_list_refusals_name_rows_ahead():
    table, _ = _example("weather")
    with pytest.raises(SimplydataError, match=r"rows_ahead= takes one whole number, or a list"):
        table.add_previous_value_column("n", from_column="temperature", rows_ahead=[1, 1])
    with pytest.raises(SimplydataError, match="not both"):
        table.add_previous_value_column("n", from_column="temperature", rows_ahead=[1, 2], rows_back=2)


# ---------------------------------------------------------------- names a statsmodels or R user types
@pytest.mark.parametrize("name, word", [
    ("ad.test", 'table.compare_shape_to("marks", "normal", test_method="anderson-darling")'),
    ("glm.nb", 'table.explain("days_absent", using=["hours"], outcome="counts that vary a lot")'),
    ("ca.jo", "table.forecast("),
    ("mauchly.test", "table.compare_spreads_of("),
])
def test_r_names_lead_to_the_word(name, word, capsys):
    sdata.help(name)
    text = " ".join(capsys.readouterr().out.split())
    assert text.split("In simplydata this is ")[1].startswith(word), text


@pytest.mark.parametrize("guess, word", [
    ("fit_kernel_density_to", "table.fit_distribution_to("),
    ("add_lagged_column", "table.add_previous_value_column("),
    ("add_lag_columns", "table.add_previous_value_column("),
    ("check_cointegration_of", "table.check_steady_over_time("),
    ("find_huber_scale_of", "table.find_summary_of("),
    ("find_robust_covariance_of", "table.find_correlation_between("),
    ("find_canonical_correlation_between", "table.find_correlation_between("),
])
def test_guessed_words_point_to_the_word(guess, word):
    table, _ = _example("school")
    with pytest.raises(AttributeError) as stop:
        getattr(table, guess)
    assert str(stop.value).split("In simplydata this is ")[1].startswith(word), str(stop.value)


# ---------------------------------------------------------------- refusals end with a call to copy that runs
def _copied(message):
    found = re.search(r"For example[,:]\s+(table\..+)$", message.strip(), re.S)
    assert found, message
    return found.group(1).strip()


CASES = [
    ("trial", lambda t: t.add_smoothed_column("s", from_column="days", test_method="kernel", sorted_by="age",
                                              window=3)),
    ("sensor", lambda t: t.explain("signal", using=["vibration"], sorted_by="time", rows_back=2, weights="vibration")),
    ("school", lambda t: t.explain(["marks", "hours"], using=["sleep"], interval=90)),
    ("school", lambda t: t.explain("marks", using=["hours"], split_gap_between="breakfast", robust_errors=True)),
    ("school", lambda t: t.explain("days_absent", using=["hours"], outcome="positive numbers or zero", interval=90)),
    ("school", lambda t: t.compare_average_to(["marks", "sleep"], [60, 8], with_seed=5)),
    ("school", lambda t: t.find_correlation_between(["hours", "sleep"], ["marks", "days_absent"],
                                                    test_method="spearman")),
    ("sensor", lambda t: t.forecast(["signal", "vibration"], sorted_by="time", rows_back=2, test_method="arima")),
    ("shop", lambda t: t.add_rolling_column("b", from_column="sales", with_column="customers", window=5,
                                            show="slope", centre=True)),
]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("name, call", CASES)
def test_leave_out_refusals_end_with_a_call_that_runs(fast, name, call):
    table, _ = _example(name, fast)
    with pytest.raises(SimplydataError) as stop:
        call(table)
    copy = _copied(str(stop.value))
    fresh, _ = _example(name, fast)
    with sdata.hide_answer_lines():
        result = eval(copy, {"table": fresh, "sdata": sdata})
    assert result is not None
