"""The model words on unusual data: ids too big for a decimal, groups without a yes or a count, infinite values and
columns without a spread. Every reference is the parent package on the same rows, or the same call with ordinary ids."""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = ["pandas", "polars"]


@pytest.fixture(params=ENGINES)
def engine(request):
    return request.param


def make(data, engine):
    if engine == "polars":
        pytest.importorskip("polars")
        return sdata.table(data, fast=True)
    return sdata.table(data)


def in_groups(ids):
    """12 groups of 10 rows whose levels differ much; ids= is the id of each group."""
    rng = np.random.default_rng(5)
    x, s = rng.normal(size=120), np.repeat(np.arange(12), 10)
    y = x + np.repeat(rng.normal(0, 2, 12), 10) + rng.normal(size=120)
    return pd.DataFrame({"y": y, "x": x, "yes": (y > 0).astype(int), "id": [ids[i] for i in s],
                         "other": [ids[(i * 5 + j) % 12] for j, i in enumerate(s)]})


BIG = [10**18 + 50 * i for i in range(12)]  # as decimals only 5 different numbers
SMALL = [100 + i for i in range(12)]  # the same order as text


# ---------------------------------------------------------------- ids above 2**53
def test_mixed_model_keeps_big_ids_apart(engine, capsys):
    import statsmodels.formula.api as smf

    data = in_groups(BIG)
    assert data["id"].astype(float).nunique() == 5
    big = make(data, engine).explain("y", using=["x"], grouped_by="id").as_pandas()
    assert "12 groups" in capsys.readouterr().out
    small = make(in_groups(SMALL), engine).explain("y", using=["x"], grouped_by="id").as_pandas()
    pd.testing.assert_frame_equal(big, small)
    data["g"] = np.repeat(np.arange(12), 10)
    fit = smf.mixedlm("y ~ x", data, groups="g").fit()
    assert big.loc[1, "estimate"] == pytest.approx(fit.params["x"], rel=1e-4)


@pytest.mark.parametrize("more", [dict(effects="for the whole population"), dict(robust_errors="id")])
def test_errors_by_group_keep_big_ids_apart(engine, more):
    more = dict(more) if "robust_errors" in more else dict(more, grouped_by="id")
    results = [make(in_groups(ids), engine).explain("yes", using=["x"], outcome="yes or no", **more).as_pandas()
               for ids in (BIG, SMALL)] if "robust_errors" not in more else [
        make(in_groups(ids), engine).explain("y", using=["x"], **more).as_pandas() for ids in (BIG, SMALL)]
    pd.testing.assert_frame_equal(*results)


def test_count_model_errors_keep_big_ids_apart(engine):
    found = []
    for ids in (BIG, SMALL):
        data = in_groups(ids).assign(n=lambda d: np.abs(d["y"]).round().astype(int))
        found.append(make(data, engine).explain("n", using=["x"], outcome="counts with any spread",
                                                robust_errors="id").as_pandas())
    pd.testing.assert_frame_equal(*found)


def test_matched_sets_keep_big_ids_apart(engine):
    found = []
    for start in (10**18, 100):
        data = {"b": [0, 1] * 8, "x": [1, 2, 3, 1, 2, 5, 4, 3, 1, 4, 2, 2, 6, 1, 3, 5.0],
                "pair": [start + int(i) for i in np.repeat(range(8), 2)]}
        found.append(make(data, engine).explain("b", using=["x"], matched_by="pair", outcome="yes or no").as_pandas())
    pd.testing.assert_frame_equal(*found)


def test_crossed_groups_keep_big_ids_apart(engine, needs_r):
    found = [make(in_groups(ids), engine).explain("y", using=["x"], grouped_by="id", crossed_with="other").as_pandas()
             for ids in (BIG, SMALL)]
    pd.testing.assert_frame_equal(*found)
