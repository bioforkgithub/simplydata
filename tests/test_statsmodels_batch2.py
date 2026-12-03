"""statsmodels batch 2 (approved by Manish 2026-12-03, "all seven with your recommendations"): regression checks,
robust errors and non-nested models, 2.0 to 2.10 of design_evidence_private/statsmodels_names_2026-12-02.md.

Each test compares the word with its parent package (statsmodels) called directly, and with R where R has the same
method, on both engines where a table is involved. Each test failed on statsmodels-batch1 7e72416 (the word refused
the call or gave another answer) and passes after its job."""
import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = [False, True]


def _example(name, fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example(name).as_pandas()
    return sdata.table(frame, fast=fast), frame


def _ols(frame, column, using):
    import statsmodels.api as sm

    used = frame.dropna(subset=[column] + using)
    return used, used[column].to_numpy(float), sm.add_constant(used[using].to_numpy(float))


# ---------------------------------------------------------------- 2.8 Newey-West (HAC) standard errors
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("spelling", ["in time order", "newey-west", "HAC"])
def test_2_8_in_time_order_is_statsmodels_hac_with_newey_wests_lag(fast, spelling, capsys):
    import statsmodels.api as sm

    table, frame = _example("shop", fast)
    got = table.explain("sales", using=["customers"], robust_errors=spelling).as_pandas()
    _, y, X = _ols(frame, "sales", ["customers"])
    lag = int(np.floor(4 * (len(y) / 100) ** (2 / 9)))
    want = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lag})
    assert got["standard error"].tolist() == pytest.approx(want.bse.tolist(), rel=1e-10)
    assert got["estimate"].tolist() == pytest.approx(want.params.tolist(), rel=1e-10)
    out = capsys.readouterr().out
    assert f"up to {lag} rows back (rows_back= not given: Newey and West's rule" in out
    assert 'statsmodels OLS(cov_type="HAC")' in out


@pytest.mark.parametrize("fast", ENGINES)
def test_2_8_rows_back_sets_the_lag(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("shop", fast)
    got = table.explain("sales", using=["customers"], robust_errors="in time order", rows_back=7).as_pandas()
    _, y, X = _ols(frame, "sales", ["customers"])
    want = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
    assert got["standard error"].tolist() == pytest.approx(want.bse.tolist(), rel=1e-10)
    assert got["p-value"].tolist() == pytest.approx(
        [2 * __import__("scipy").stats.t.sf(abs(t), len(y) - 2) for t in want.params / want.bse], rel=1e-8)
    assert "up to 7 rows back (rows_back=7)" in capsys.readouterr().out


def test_2_8_in_time_order_equals_r_newey_west(needs_r):
    from simplydata._r import r_call

    table, frame = _example("shop")
    with sdata.hide_answer_lines():
        got = table.explain("sales", using=["customers"], robust_errors="in time order", rows_back=4).as_pandas()
    used, y, X = _ols(frame, "sales", ["customers"])
    r = r_call("m <- lm(y ~ x); sqrt(diag(sandwich::NeweyWest(m, lag = 4, prewhite = FALSE, adjust = FALSE)))",
               packages=("sandwich",), y=y, x=X[:, 1])
    assert got["standard error"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-9)


def test_2_8_rows_back_and_in_time_order_are_refused_where_they_do_not_fit():
    table, _ = _example("shop")
    with pytest.raises(SimplydataError, match='goes with robust_errors="in time order"'):
        table.explain("sales", using=["customers"], rows_back=4)
    with pytest.raises(SimplydataError, match="whole number of rows"):
        table.explain("sales", using=["customers"], robust_errors="in time order", rows_back=2.5)
    with pytest.raises(SimplydataError, match='works with outcome="numbers"'):
        table.explain("customers", using=["sales"], outcome="counts", robust_errors="in time order")


# ---------------------------------------------------------------- 2.9 two-way clusters and panel Newey-West
@pytest.mark.parametrize("fast", ENGINES)
def test_2_9_two_columns_are_statsmodels_two_way_clusters(fast, capsys):
    import statsmodels.api as sm

    table, frame = _example("growth", fast)
    got = table.explain("forest", using=["population"], robust_errors=["country", "year"]).as_pandas()
    used, y, X = _ols(frame, "forest", ["population"])
    groups = np.column_stack([pd.factorize(used["country"])[0], pd.factorize(used["year"])[0]])
    want = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": groups})
    assert got["standard error"].tolist() == pytest.approx(want.bse.tolist(), rel=1e-10)
    out = capsys.readouterr().out
    assert 'rows of the same "country" (4 groups) and rows of the same "year"' in out
    assert 'Note: only 4 groups in "country"' in out


def test_2_9_two_way_clusters_equal_r_vcovcl(needs_r):
    from simplydata._r import r_call

    table, frame = _example("growth")
    with sdata.hide_answer_lines():
        got = table.explain("forest", using=["population"], robust_errors=["country", "year"]).as_pandas()
    used, y, X = _ols(frame, "forest", ["population"])
    r = r_call("m <- lm(y ~ x); sqrt(diag(sandwich::vcovCL(m, cluster = ~ a + b)))", packages=("sandwich",), y=y,
               x=X[:, 1], a=used["country"].to_numpy(str), b=used["year"].astype(str).to_numpy(str))
    assert got["standard error"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-9)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("items", [["shop", "in time order"], ["in time order", "shop"]])
def test_2_9_a_column_and_in_time_order_is_statsmodels_hac_panel(fast, items, capsys):
    import statsmodels.api as sm

    table, frame = _example("shop", fast)
    got = table.explain("sales", using=["customers"], robust_errors=items, rows_back=3).as_pandas()
    used, y, X = _ols(frame, "sales", ["customers"])
    want = sm.OLS(y, X).fit(cov_type="hac-panel", cov_kwds={"groups": pd.factorize(used["shop"])[0], "maxlags": 3})
    assert got["standard error"].tolist() == pytest.approx(want.bse.tolist(), rel=1e-10)
    assert 'statsmodels OLS(cov_type="hac-panel")' in capsys.readouterr().out


def test_2_9_lists_are_checked():
    table, frame = _example("shop")
    with pytest.raises(SimplydataError, match="list of two"):
        table.explain("sales", using=["customers"], robust_errors=["shop"])
    with pytest.raises(SimplydataError, match="not a column of the table"):
        table.explain("sales", using=["customers"], robust_errors=["store", "in time order"])
    with pytest.raises(SimplydataError, match="two different items"):
        table.explain("sales", using=["customers"], robust_errors=["shop", "shop"])
    mixed = sdata.table(frame.iloc[np.r_[0:10, 90:100, 10:20]].reset_index(drop=True))
    with pytest.raises(SimplydataError, match='needs the rows of each "shop" together'):
        mixed.explain("sales", using=["customers"], robust_errors=["shop", "in time order"])
