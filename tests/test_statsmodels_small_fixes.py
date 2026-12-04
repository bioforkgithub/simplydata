"""Small fixes left over from the statsmodels work (2026-12-04).

1. explain(outcome="groups", matched_by=) on matched sets too small for statsmodels ConditionalMNLogit to give the
   covariance of its effects: a plain stop with the reason and what to do, never statsmodels' raw "need covariance
   of parameters" error. Results still come from statsmodels whenever it can fit (test_4_8_* in
   tests/test_statsmodels_batch4.py).
2. compare_average_to(test_method="z", sides=1): the open end of the one-sided interval is +inf or -inf, as R
   t.test() and statsmodels' own one-sided intervals give it (R BSDA::z.test() leaves it NA).

Each test fails on 755b0f3 and passes after its fix.
"""
import math
import warnings

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]


# ---------------------------------------------------------------- 1. tiny matched sets with outcome="groups"
def _tiny_sets():
    """3 matched sets of 2 rows: within each set "price" tells the two choices apart perfectly."""
    return pd.DataFrame({"choice": ["bus", "car", "car", "walk", "walk", "bus"], "price": [1.0, 2, 3, 1, 2, 5],
                         "person": [1, 1, 2, 2, 3, 3]})


def test_statsmodels_itself_gives_no_covariance_on_these_sets():
    from statsmodels.discrete.conditional_models import ConditionalMNLogit

    frame = _tiny_sets()
    codes = frame["choice"].map({"bus": 0, "car": 1, "walk": 2}).to_numpy(float)
    model = ConditionalMNLogit(codes, frame[["price"]].to_numpy(float), groups=frame["person"].to_numpy())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = model.fit(start_params=np.zeros(2), method="bfgs", maxiter=5000, disp=0)
        assert result.normalized_cov_params is None  # its Hessian could not be inverted
        with pytest.raises(ValueError, match="need covariance of parameters"):
            result.bse


@pytest.mark.parametrize("fast", ENGINES)
def test_tiny_matched_sets_stop_with_the_reason_and_what_to_do(fast):
    table = sdata.table(_tiny_sets(), fast=fast)
    with pytest.raises(SimplydataError) as info:
        table.explain("choice", using=["price"], outcome="groups", matched_by="person")
    message = str(info.value)
    assert isinstance(info.value, ValueError)  # still the ValueError statsmodels raised, for except ValueError
    assert "need covariance" not in message
    assert message == (
        'statsmodels ConditionalMNLogit fitted these rows but cannot give the standard errors of the effects: the '
        'sets of "person" are too small to pin them down (3 sets, the largest has 2 rows). Often a column then tells '
        "the groups apart perfectly within each set.\n"
        'Use more sets or more rows in each set of "person", or fewer columns in using=.')


# ---------------------------------------------------------------- 2. the open end of a one-sided z interval
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("sides, open_end", [(dict(higher="average"), "high"), (dict(lower="average"), "low")])
def test_one_sided_z_interval_has_an_infinite_open_end(fast, sides, open_end, needs_r, capsys):
    from statsmodels.stats.weightstats import _zconfint_generic

    values = np.array([9.0, 10, 11, 12, 13, 8, 14])
    table = sdata.table(pd.DataFrame({"x": values}), fast=fast)
    got = table.compare_average_to("x", 9, test_method="z", standard_deviation=2, sides=1, **sides).as_pandas()
    low, high = got["average 95 % CI low"].iloc[0], got["average 95 % CI high"].iloc[0]
    # statsmodels' own one-sided z interval with a known spread: (low, inf) for "larger", (-inf, high) for "smaller"
    alternative = "larger" if open_end == "high" else "smaller"
    want = _zconfint_generic(values.mean(), 2 / math.sqrt(len(values)), 0.05, alternative)
    assert (low, high) == pytest.approx(want, rel=1e-12)
    assert (high == math.inf) if open_end == "high" else (low == -math.inf)
    said = capsys.readouterr().out
    assert ("one-sided 95 % CI of the average at least" if open_end == "high" else
            "one-sided 95 % CI of the average at most") in said
    assert "nan" not in said
