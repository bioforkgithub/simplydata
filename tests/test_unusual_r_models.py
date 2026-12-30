"""The model words that need R, on unusual data: plain advice before R stops, a note where a ratio cannot be estimated, no
interval where R gives NA, and the Cox model where only its check fails."""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = ["pandas", "polars"]
N = 120


@pytest.fixture(params=ENGINES)
def make(request):
    def build(data):
        if request.param == "polars":
            pytest.importorskip("polars")
            return sdata.table({k: list(v) for k, v in data.items()}, fast=True)
        return sdata.table(data)
    return build


def rows(**changed):
    rng = np.random.default_rng(5)
    x, z = rng.normal(size=N), rng.normal(size=N)
    data = {"x": x, "z": z, "g": np.tile(["a", "b", "c"], 40), "id": np.repeat(np.arange(12), 10),
            "it": np.tile(np.arange(10), 12), "share": rng.beta(4, 5, N),
            "n": np.where(rng.random(N) < .35, 0, rng.poisson(np.exp(.6 + .4 * x))), "y": 2 * x + rng.normal(size=N),
            "time": rng.exponential(20, N) + 1, "died": rng.integers(0, 2, N)}
    data["yes"] = np.where(data["y"] + rng.normal(size=N) > 0, "yes", "no")
    data.update(changed)
    return pd.DataFrame(data)


def with_one(name, value):
    data = rows()
    data[name] = data[name].astype(float)
    data.loc[0, name] = value
    return data


GAPS = dict(empty_cells="multiple imputation")
SURVIVAL = dict(time="time", event="died")
WORDS = {
    "curve": ("y", lambda t: t.explain("y", using=["x"], curve_for="x")),
    "percentile": ("y", lambda t: t.explain("y", using=["x"], for_percentile=50)),
    "shares": ("share", lambda t: t.explain("share", using=["x"], outcome="shares")),
    "zeros": ("n", lambda t: t.explain("n", using=["x"], outcome="counts with many zeros")),
    "two steps": ("n", lambda t: t.explain("n", using=["x"], outcome="counts in two steps")),
    "mixed counts": ("n", lambda t: t.explain("n", using=["x"], outcome="counts", grouped_by="id")),
    "crossed": ("y", lambda t: t.explain("y", using=["x"], grouped_by="id", crossed_with="it")),
    "averages": ("y", lambda t: t.find_model_averages_of("y", for_each_group_in="g", using=["x"])),
    "lasso": ("y", lambda t: t.find_columns_that_predict("y", using=["x", "z"])),
    "Cox": ("time", lambda t: t.explain_survival(using=["x"], **SURVIVAL)),
    "Weibull": ("time", lambda t: t.explain_survival(using=["x"], distribution="weibull", **SURVIVAL)),
}


FILLED = {
    "explain": lambda t: t.explain("y", using=["x", "z"], **GAPS),
    "correlation": lambda t: t.find_correlation_between("x", "z", **GAPS),
    "Cox": lambda t: t.explain_survival(using=["x", "z"], **SURVIVAL, **GAPS),
}


@pytest.mark.parametrize("word", FILLED)
def test_what_cannot_be_filled_in_is_said(make, needs_r, word):
    gaps = rows()
    gaps.loc[:9, "z"] = np.nan
    infinite = gaps.copy()
    infinite.loc[20, "x"] = np.inf
    with pytest.raises(SimplydataError, match='"x" holds 1 infinite value'):
        FILLED[word](make(infinite))
    one = gaps.assign(x=[1.0] + [np.nan] * (N - 1))
    with pytest.raises(SimplydataError, match='"x" has only one different value'):
        FILLED[word](make(one))


def test_a_model_of_filled_in_tables_without_events_or_spread(make, needs_r):
    gaps = rows(died=[0] * N)
    gaps.loc[:9, "z"] = np.nan
    with pytest.raises(SimplydataError, match="found no events"):
        FILLED["Cox"](make(gaps))
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        FILLED["explain"](make(gaps.assign(y=2.0)))


def none_in_b(**more):
    data = rows()
    b = data["g"] == "b"
    return data.assign(yes=np.where(b, "no", data["yes"]), n=np.where(b, 0, data["n"]), died=np.where(b, 0, data["died"]),
                       plus=np.where(b, data["n"] + 1, data["n"]), few=np.minimum(data["n"], 1), **more)


NO_END = {
    "curve, yes or no": lambda t: t.explain("yes", using=["x", "g"], curve_for="x", outcome="yes or no"),
    "curve, counts": lambda t: t.explain("n", using=["x", "g"], curve_for="x", outcome="counts"),
    "zeros": lambda t: t.explain("plus", using=["x", "g"], outcome="counts with many zeros"),
    "two steps": lambda t: t.explain("plus", using=["x", "g"], outcome="counts in two steps"),
    "averages, yes or no": lambda t: t.find_model_averages_of("yes", for_each_group_in="g", using=["x"], outcome="yes or no"),
    "averages, counts": lambda t: t.find_model_averages_of("n", for_each_group_in="g", using=["x"], outcome="counts"),
    "filled in, yes or no": lambda t: t.explain("yes", using=["g", "z"], outcome="yes or no", **GAPS),
    "filled in, counts": lambda t: t.explain("n", using=["g", "z"], outcome="counts", **GAPS),
}


@pytest.mark.parametrize("word", NO_END)
def test_a_ratio_that_cannot_be_estimated_is_said(make, needs_r, word, capsys):
    data = none_in_b()
    if "filled" in word:
        data.loc[:9, "z"] = np.nan
    NO_END[word](make(data))
    assert "cannot be estimated" in capsys.readouterr().out
    fine = rows().assign(plus=rows()["n"])
    if "filled" in word:
        fine.loc[:9, "z"] = np.nan
    NO_END[word](make(fine))
    assert "cannot be estimated" not in capsys.readouterr().out


def test_no_interval_where_r_gives_none(make, needs_r, capsys):
    found = make(none_in_b()).explain("n", using=["g"], outcome="counts in two steps").as_pandas()
    out = capsys.readouterr().out
    assert "infinite to infinite" not in out and "95 % CI cannot be worked out" in out
    assert found["95 % CI high"].isna().any() and not np.isinf(found["95 % CI high"].astype(float)).any()
