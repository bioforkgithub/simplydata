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


# ---------------------------------------------------------------- 2.10 non-nested models
def _two_fits(frame):
    import statsmodels.api as sm

    used = frame.dropna(subset=["marks", "hours", "sleep"])
    y = used["marks"].to_numpy(float)
    first = sm.OLS(y, sm.add_constant(used[["hours"]].to_numpy(float))).fit()
    second = sm.OLS(y, sm.add_constant(used[["sleep"]].to_numpy(float))).fit()
    return used, first, second


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("value, spelling", [("j", "j"), ("j", "J test"), ("cox", "cox"),
                                             ("combined model", "combined model"), ("combined model", "encompassing")])
def test_2_10_non_nested_tests_are_statsmodels_both_ways(fast, value, spelling, capsys):
    from statsmodels.stats import diagnostic

    table, frame = _example("school", fast)
    got = table.compare_models("marks", using=["hours"], against=["sleep"], test_method=spelling).as_pandas()
    _, using, against = _two_fits(frame)
    if value == "j":
        want = [diagnostic.compare_j(against, using, result_object=True)[:2],
                diagnostic.compare_j(using, against, result_object=True)[:2]]
    elif value == "cox":
        want = [diagnostic.compare_cox(using, against, result_object=True)[:2],
                diagnostic.compare_cox(against, using, result_object=True)[:2]]
    else:
        both = diagnostic.compare_encompassing(using, against)
        want = [tuple(both.iloc[i, :2]) for i in range(2)]
    tests = got.iloc[2:]
    assert len(got) == 4
    assert tests["term"].str.endswith("does the against= model add to the using= model?").tolist() == [True, False]
    assert tests["statistic"].tolist() == pytest.approx([w[0] for w in want], rel=1e-10)
    assert tests["p-value"].tolist() == pytest.approx([w[1] for w in want], rel=1e-10, abs=1e-300)
    assert "lmtest::" in capsys.readouterr().out


def test_2_10_non_nested_tests_equal_r_lmtest(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    used, _, _ = _two_fits(frame)
    r = r_call("m1 <- lm(y ~ a); m2 <- lm(y ~ b); list(j = unname(as.matrix(lmtest::jtest(m1, m2))), "
               "c = unname(as.matrix(lmtest::coxtest(m1, m2))), e = unname(as.matrix(lmtest::encomptest(m1, m2))))",
               packages=("lmtest",), y=used["marks"].to_numpy(float), a=used["hours"].to_numpy(float),
               b=used["sleep"].to_numpy(float))
    for value, key, column in (("j", "j", 2), ("cox", "c", 2), ("combined model", "e", 2)):
        with sdata.hide_answer_lines():
            got = table.compare_models("marks", using=["hours"], against=["sleep"], test_method=value).as_pandas()
        want = np.asarray(r[key], dtype=float)
        assert got["statistic"].iloc[2:].tolist() == pytest.approx(want[:, column].tolist(), rel=1e-8)
        assert got["p-value"].iloc[2:].tolist() == pytest.approx(want[:, 3].tolist(), rel=1e-8, abs=1e-300)


def test_2_10_without_test_method_the_note_names_the_tests(capsys):
    table, _ = _example("school")
    table.compare_models("marks", using=["hours"], against=["sleep"])
    assert 'test_method="j" (J test), "cox" (Cox test) or "combined model"' in capsys.readouterr().out


def test_2_10_test_method_is_for_non_nested_least_squares_models():
    table, _ = _example("school")
    with pytest.raises(SimplydataError, match="neither holds every column"):
        table.compare_models("marks", using=["hours"], against=["hours", "sleep"], test_method="j")
    with pytest.raises(SimplydataError, match='outcome="numbers"'):
        table.compare_models("passed", using=["hours"], against=["sleep"], outcome="yes or no", test_method="cox")
    with pytest.raises(SimplydataError, match="test_method"):
        table.compare_models("marks", using=["hours"], against=["sleep"], test_method="davidson-mackinnon")


# ---------------------------------------------------------------- 2.0 to 2.7 the tests, rows of show="numbers"
def _northgate(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("shop").as_pandas()
    frame = frame[frame["shop"] == "Northgate"].reset_index(drop=True)
    shuffled = frame.sample(frac=1, random_state=3).reset_index(drop=True)  # sorted_by= must put the rows back
    return sdata.table(shuffled, fast=fast), frame


def _row(numbers, check):
    found = numbers[numbers["check"] == check]
    assert len(found) == 1, check
    return found.iloc[0]


def _parent_checks(y, X, timed, lag=None):
    """Each further check called directly in statsmodels, on rows already in order."""
    import statsmodels.api as sm
    from statsmodels.stats import diagnostic as d
    from statsmodels.stats.stattools import durbin_watson

    fit = sm.OLS(y, X).fit()
    gq = d.het_goldfeldquandt(y, X, store=True)
    white = d.spec_white(fit.resid, X)
    reset = d.linear_reset(fit, power=3, use_f=True)
    # Harvey-Collier as Harvey & Collier (1977) and R lmtest::harvtest(): the t-test of all n - k recursive residuals,
    # its size as R gives it (statsmodels' own linear_harvey_collier starts at index 3 whatever k; see
    # test_the_differences_from_r_lmtest_are_statsmodels_own_settings)
    from scipy import stats

    k = X.shape[1]
    recursive = np.asarray(d.recursive_olsresiduals(fit, skip=k)[3])[k:]
    hc = stats.ttest_1samp(recursive, 0)
    want = {"Durbin-Watson statistic": (durbin_watson(fit.resid), np.nan, np.nan),
            # F's p-value with statsmodels' own df_fval, as R lmtest::gqtest(); gq[1] has the two df swapped
            "Goldfeld-Quandt test (F)": (gq[0], gq[3].df_fval[0], stats.f.sf(gq[0], *gq[3].df_fval)),
            "White's specification test (chi-square)": (white[0], white[2], white[1]),
            "RESET test (F)": (float(np.squeeze(reset.fvalue)), reset.df_num, reset.pvalue),
            "Harvey-Collier test (t)": (abs(hc.statistic), len(recursive) - 1, hc.pvalue),
            "Rainbow test (F)": d.linear_rainbow(fit) + (None,),
            "Lagrange multiplier test of linearity (chi-square)": d.linear_lm(fit.resid, X)[:2] + (None,)}
    want["Rainbow test (F)"] = (want["Rainbow test (F)"][0], np.nan, want["Rainbow test (F)"][1])
    lm = want["Lagrange multiplier test of linearity (chi-square)"]
    want["Lagrange multiplier test of linearity (chi-square)"] = (lm[0], np.nan, lm[1])
    if timed:
        bg = d.acorr_breusch_godfrey(fit, nlags=lag, store=True)
        al = d.acorr_lm(fit.resid, nlags=lag, store=True)
        arch = d.het_arch(fit.resid, nlags=lag, store=True)
        cusum = d.breaks_cusumolsresid(fit.resid, ddof=X.shape[1])
        want.update({"Breusch-Godfrey test (chi-square)": (bg[0], bg[4].usedlag, bg[1]),
                     "Lagrange multiplier test for autocorrelation (chi-square)": (al[0], al[4].usedlag, al[1]),
                     "ARCH test (chi-square)": (arch[0], arch[4].usedlag, arch[1]),
                     "OLS-CUSUM test (sup |B|)": (cusum[0], np.nan, cusum[1]),
                     "Hansen's test (L)": (d.breaks_hansen(fit)[0], X.shape[1] + 1, np.nan)})
    return want


def _same(got, want):
    for check, (value, df, p) in want.items():
        row = _row(got, check)
        assert row["value"] == pytest.approx(float(value), rel=1e-10), check
        assert row["df"] == pytest.approx(float(df), rel=1e-12, nan_ok=True), check
        assert row["p-value"] == pytest.approx(float(p), rel=1e-10, nan_ok=True), check


@pytest.mark.parametrize("fast", ENGINES)
def test_2_1_to_2_7_the_always_rows_are_statsmodels_in_table_order(fast, capsys):
    table, frame = _example("school", fast)
    got = table.check_model_of("marks", using=["hours", "sleep"], show="numbers").as_pandas()
    _, y, X = _ols(frame, "marks", ["hours", "sleep"])
    want = _parent_checks(y, X, timed=False)
    _same(got, want)
    assert len(got) == 5 + len(want)  # the five rows of before, then one row per further check
    assert "Breusch-Godfrey test (chi-square)" not in got["check"].tolist()  # time order needs sorted_by=
    out = capsys.readouterr().out
    assert "What the further checks ask:" in out and "Durbin-Watson statistic: are next-door residuals alike?" in out


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("lag", [None, 4])
def test_2_1_to_2_7_sorted_by_adds_the_time_order_tests_on_sorted_rows(fast, lag, capsys):
    table, frame = _northgate(fast)
    got = table.check_model_of("sales", using=["customers"], sorted_by="date", rows_back=lag,
                               show="numbers").as_pandas()
    _, y, X = _ols(frame, "sales", ["customers"])  # the rows in date order, as in the example file
    want = _parent_checks(y, X, timed=True, lag=lag)
    _same(got, want)
    assert _row(got, "Breusch-Godfrey test (chi-square)")["df"] == (4 if lag else 10)
    out = capsys.readouterr().out
    assert "in five pictures" in out and '5. recursive CUSUM (rows in "date" order)' in out


def test_2_7_the_cusum_picture_is_statsmodels_recursive_olsresiduals(capsys):
    import statsmodels.api as sm
    from statsmodels.stats.diagnostic import recursive_olsresiduals

    table, frame = _northgate()
    page = table.check_model_of("sales", using=["customers"], sorted_by="date")
    _, y, X = _ols(frame, "sales", ["customers"])
    found = recursive_olsresiduals(sm.OLS(y, X).fit())
    drawn = page._check_numbers["further"]["cusum"]
    assert drawn["cusum"].tolist() == pytest.approx(found[5][1:].tolist(), rel=1e-10)
    assert drawn["bounds"].ravel().tolist() == pytest.approx(np.asarray(found[6]).ravel().tolist(), rel=1e-12)
    capsys.readouterr()


def test_2_0_the_picture_printout_names_only_the_tests_that_flag_a_problem(capsys):
    table, _ = _northgate()
    table.check_model_of("sales", using=["customers"], sorted_by="date")
    out = capsys.readouterr().out
    assert 'Further checks (rows in "date" order) that flag a problem (p below 0.05); show="numbers" gives all 12:' in out
    named = [line.split(":")[0].strip() for line in out.splitlines()
             if line.startswith("  ") and "test" in line and "would show this much if all were fine" in line]
    assert named == ["Goldfeld-Quandt test (F)", "White's specification test (chi-square)", "Rainbow test (F)"]
    school, _ = _example("school")
    school.check_model_of("marks", using=["hours", "sleep"])
    out = capsys.readouterr().out
    assert "Further checks (rows in table order; sorted_by= adds the tests of time order) that flag a problem" in out
    named = [line.split(":")[0].strip() for line in out.splitlines()
             if line.startswith("  ") and "would show this much if all were fine" in line]
    assert named == ["Harvey-Collier test (t)"]


def test_2_1_to_2_7_equal_r_lmtest(needs_r):
    from simplydata._r import r_call

    table, frame = _northgate()
    with sdata.hide_answer_lines():
        got = table.check_model_of("sales", using=["customers"], sorted_by="date", rows_back=4,
                                   show="numbers").as_pandas()
    _, y, X = _ols(frame, "sales", ["customers"])
    r = r_call("m <- lm(y ~ x); list(dw = unname(lmtest::dwtest(m)$statistic), "
               "bg = unname(lmtest::bgtest(m, order = 4)$statistic), bgp = lmtest::bgtest(m, order = 4)$p.value, "
               "gq = unname(lmtest::gqtest(m)$statistic), reset = unname(lmtest::resettest(m)$statistic), "
               "resetp = lmtest::resettest(m)$p.value)", packages=("lmtest",), y=y, x=X[:, 1])
    r = {k: float(np.asarray(v)[0]) for k, v in r.items()}
    assert _row(got, "Durbin-Watson statistic")["value"] == pytest.approx(r["dw"], rel=1e-9)
    assert _row(got, "Breusch-Godfrey test (chi-square)")["value"] == pytest.approx(r["bg"], rel=1e-9)
    assert _row(got, "Breusch-Godfrey test (chi-square)")["p-value"] == pytest.approx(r["bgp"], rel=1e-9)
    assert _row(got, "Goldfeld-Quandt test (F)")["value"] == pytest.approx(r["gq"], rel=1e-9)
    # RESET: statsmodels and R build the powers of the fitted values in their own way (agree to 2e-9 here)
    assert _row(got, "RESET test (F)")["value"] == pytest.approx(r["reset"], rel=1e-7)
    assert _row(got, "RESET test (F)")["p-value"] == pytest.approx(r["resetp"], rel=1e-7)


def test_2_6_harvey_collier_equals_r_lmtest_harvtest_on_the_school_table(needs_r):
    # (with R the word's test is R harvtest itself; the one-column Northgate model is checked in
    # test_the_differences_from_r_lmtest_are_statsmodels_own_settings, where statsmodels' own linear_harvey_collier
    # differs from R)
    from simplydata._r import r_call

    table, frame = _example("school")
    with sdata.hide_answer_lines():
        got = table.check_model_of("marks", using=["hours", "sleep"], show="numbers").as_pandas()
    _, y, X = _ols(frame, "marks", ["hours", "sleep"])
    r = r_call("h <- lmtest::harvtest(lm(y ~ a + b)); c(unname(h$statistic), h$p.value)", packages=("lmtest",), y=y,
               a=X[:, 1], b=X[:, 2])
    assert _row(got, "Harvey-Collier test (t)")["value"] == pytest.approx(float(np.asarray(r)[0]), rel=1e-9)
    assert _row(got, "Harvey-Collier test (t)")["p-value"] == pytest.approx(float(np.asarray(r)[1]), rel=1e-9)


def test_2_0_sorted_by_and_rows_back_are_checked():
    table, _ = _northgate()
    with pytest.raises(SimplydataError, match="rows_back= on check_model_of\\(\\) goes with sorted_by="):
        table.check_model_of("sales", using=["customers"], rows_back=4)
    with pytest.raises(SimplydataError, match="1 or more"):
        table.check_model_of("sales", using=["customers"], sorted_by="date", rows_back=0)
    with pytest.raises(SimplydataError, match='outcome="numbers", without grouped_by='):
        table.check_model_of("customers", using=["sales"], outcome="counts", sorted_by="date")
    shops, _ = _example("shop")
    with pytest.raises(SimplydataError, match='Some rows have the same "date"'):
        shops.check_model_of("sales", using=["customers"], sorted_by="date")
    with pytest.raises(SimplydataError, match="numbers or dates"):
        shops.check_model_of("sales", using=["customers"], sorted_by="shop")


# ---------------------------------------------------------------- robust_errors= with weights= (2026-12-03)
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("kind", [True, "HC1", "school", "in time order", ["school", "class"]])
def test_robust_errors_with_weights_are_statsmodels_wls(fast, kind):
    import statsmodels.api as sm

    table, frame = _example("school", fast)
    with sdata.hide_answer_lines():
        got = table.explain("marks", using=["hours"], weights="sleep", robust_errors=kind).as_pandas()
    columns = ["school", "class"] if isinstance(kind, list) else ["school"] if kind == "school" else []
    used, y, X = _ols(frame.dropna(subset=columns + ["sleep"]), "marks", ["hours"])
    model = sm.WLS(y, X, weights=used["sleep"].to_numpy(float))
    if kind in (True, "HC1"):
        want = model.fit(cov_type="HC3" if kind is True else "HC1")
    elif kind == "school":
        want = model.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(used["school"])[0]})
    elif kind == "in time order":
        want = model.fit(cov_type="HAC", cov_kwds={"maxlags": int(np.floor(4 * (len(y) / 100) ** (2 / 9)))})
    else:
        groups = np.column_stack([pd.factorize(used["school"])[0], pd.factorize(used["class"])[0]])
        want = model.fit(cov_type="cluster", cov_kwds={"groups": groups})
    assert got["estimate"].tolist() == pytest.approx(want.params.tolist(), rel=1e-10)
    assert got["standard error"].tolist() == pytest.approx(want.bse.tolist(), rel=1e-10)


def test_robust_errors_with_weights_equal_r_sandwich_of_the_weighted_model(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    frame = frame.dropna(subset=["school", "class", "sleep"])  # the same rows for the three kinds
    table = sdata.table(frame)
    used, y, X = _ols(frame, "marks", ["hours"])
    r = r_call("m <- lm(y ~ x, weights = w); list(h3 = sqrt(diag(sandwich::vcovHC(m, type = 'HC3'))), "
               "nw = sqrt(diag(sandwich::NeweyWest(m, lag = 4, prewhite = FALSE, adjust = FALSE))), "
               "c2 = sqrt(diag(sandwich::vcovCL(m, cluster = ~g + h))))", packages=("sandwich",), y=y, x=X[:, 1],
               w=used["sleep"].to_numpy(float), g=used["school"].to_numpy(str), h=used["class"].to_numpy(str))
    for kind, key in ((True, "h3"), ("in time order", "nw"), (["school", "class"], "c2")):
        with sdata.hide_answer_lines():
            got = table.explain("marks", using=["hours"], weights="sleep", robust_errors=kind,
                                **({"rows_back": 4} if kind == "in time order" else {})).as_pandas()
        assert got["standard error"].tolist() == pytest.approx(np.asarray(r[key], dtype=float).tolist(), rel=1e-9)


def test_robust_errors_with_weights_for_counts_equal_r_sandwich_of_glm_weights(needs_r):
    from simplydata._r import r_call

    table, frame = _example("school")
    with sdata.hide_answer_lines():
        got = table.explain("days_absent", using=["hours"], outcome="counts", weights="sleep",
                            robust_errors=True).as_pandas()
    used = frame.dropna(subset=["days_absent", "hours", "sleep"])
    r = r_call("m <- glm(y ~ x, family = poisson, weights = w); sqrt(diag(sandwich::vcovHC(m, type = 'HC3')))",
               packages=("sandwich",), y=used["days_absent"].to_numpy(float), x=used["hours"].to_numpy(float),
               w=used["sleep"].to_numpy(float))
    assert got["standard error"].tolist() == pytest.approx(np.asarray(r, dtype=float).tolist(), rel=1e-7)


def test_in_time_order_with_weight_0_rows_is_refused():
    table = sdata.table({"y": [1.0, 2.5, 2.9, 4.2, 5.1, 6.3, 6.8, 8.4], "x": [1, 2, 3, 4, 5, 6, 7, 8],
                         "w": [1, 1, 0, 1, 2, 1, 1, 1]})
    with pytest.raises(SimplydataError, match="rows with weight 0"):
        table.explain("y", using=["x"], weights="w", robust_errors="in time order")


# ---------------------------------------------------------------- where statsmodels and R lmtest differ, and why
def test_the_differences_from_r_lmtest_are_statsmodels_own_settings(needs_r):
    """The word gives statsmodels' number for the Rainbow test. R lmtest differs in one setting, shown here:
    statsmodels' middle half starts at row ceil(n / 4) + 1, R raintest's at the ceiling of the first quartile of 1..n.
    Two faults of statsmodels 0.15 are not settings, and there the word gives R's numbers. Goldfeld-Quandt:
    het_goldfeldquandt() takes its p-value with the two degrees of freedom swapped, which matters when n is odd (final
    check, 2026-12-30; F and its df_fval are right). Harvey-Collier:
    linear_harvey_collier takes its t-test from index 3 of the recursive residuals whatever the number of model
    values k, so with k = 2 it leaves out the first one (Harvey & Collier 1977 and R use all n - k). The word gives
    R harvtest's test (chapter 9 fix round)."""
    import statsmodels.api as sm
    from scipy import stats
    from simplydata._r import r_call
    from statsmodels.stats import diagnostic as d

    table, frame = _northgate()
    with sdata.hide_answer_lines():
        got = table.check_model_of("sales", using=["customers"], sorted_by="date", show="numbers").as_pandas()
    _, y, X = _ols(frame, "sales", ["customers"])
    n, k = X.shape
    fit = sm.OLS(y, X).fit()
    low = int(np.ceil(0.25 * n))
    r = r_call("m <- lm(y ~ x); g <- lmtest::gqtest(m); list(hc = unname(lmtest::harvtest(m)$statistic), "
               "rain = unname(lmtest::raintest(m)$statistic), "
               "rain_sm = unname(lmtest::raintest(m, center = c)$statistic), gq = unname(g$statistic), "
               "gqp = g$p.value, df = unname(g$parameter))", packages=("lmtest",), y=y, x=X[:, 1],
               c=0.25 + (low - 0.5) / (n - 1))
    r = {key: np.asarray(v, dtype=float) for key, v in r.items()}
    # Harvey-Collier: R's value is the t-test from index k, and so is the word's; statsmodels' own
    # linear_harvey_collier starts at index 3 and differs
    recursive = d.recursive_olsresiduals(fit)[3]
    assert r["hc"][0] == pytest.approx(abs(stats.ttest_1samp(recursive[k:], 0).statistic), rel=1e-9)
    assert _row(got, "Harvey-Collier test (t)")["value"] == pytest.approx(r["hc"][0], rel=1e-9)
    assert abs(d.linear_harvey_collier(fit).statistic) != pytest.approx(r["hc"][0], rel=1e-3)
    # Rainbow: R with statsmodels' middle half gives the word's number (for these 83 rows both start at row 22, so
    # R's default agrees too; for the school table's 161 rows and stackloss's 21 they start one row apart)
    assert _row(got, "Rainbow test (F)")["value"] == pytest.approx(r["rain_sm"][0], rel=1e-9)
    # Goldfeld-Quandt: the same F and p-value as R; statsmodels' own p-value has the degrees of freedom swapped
    row = _row(got, "Goldfeld-Quandt test (F)")
    assert row["value"] == pytest.approx(r["gq"][0], rel=1e-9)
    assert r["gqp"][0] == pytest.approx(stats.f.sf(row["value"], r["df"][0], r["df"][1]), rel=1e-9)
    assert row["p-value"] == pytest.approx(r["gqp"][0], rel=1e-9)
    assert row["p-value"] == pytest.approx(0.048878218124222064, rel=1e-9)
    assert d.het_goldfeldquandt(y, X)[1] == pytest.approx(stats.f.sf(row["value"], r["df"][1], r["df"][0]), rel=1e-9)


# R 4.6.2: g <- lmtest::gqtest(lm(stack.loss ~ ., stackloss)); 0.9198702 before (final check, 2026-12-30)
STACKLOSS_F, STACKLOSS_P = 0.296950041073409, 0.931364285350364


@pytest.mark.parametrize("fast", ENGINES)
def test_goldfeld_quandt_with_an_odd_number_of_rows_is_r_gqtest(fast):
    from statsmodels.stats import diagnostic as d

    y = [42, 37, 37, 28, 18, 18, 19, 20, 15, 14, 14, 13, 11, 12, 8, 7, 8, 8, 9, 15, 15]
    x = {"air": [80, 80, 75, 62, 62, 62, 62, 62, 58, 58, 58, 58, 58, 58, 50, 50, 50, 50, 50, 56, 70],
         "water": [27, 27, 25, 24, 22, 23, 24, 24, 23, 18, 18, 17, 18, 19, 18, 18, 19, 19, 20, 20, 20],
         "acid": [89, 88, 90, 87, 87, 87, 93, 93, 87, 80, 89, 88, 82, 93, 89, 86, 72, 79, 80, 82, 91]}

    def quandt(rows):
        frame = pd.DataFrame({"loss": y, **x}).head(rows)
        with sdata.hide_answer_lines():
            got = sdata.table(frame, fast=fast).check_model_of("loss", using=list(x), show="numbers").as_pandas()
        own = d.het_goldfeldquandt(frame["loss"].to_numpy(float), np.column_stack([np.ones(rows), frame[list(x)]]))
        return _row(got, "Goldfeld-Quandt test (F)"), own

    row, _ = quandt(21)
    assert (row["value"], row["p-value"]) == (pytest.approx(STACKLOSS_F, rel=1e-9), pytest.approx(STACKLOSS_P, rel=1e-9))
    row, own = quandt(20)  # an even number of rows: the halves are alike, statsmodels' own p-value is right
    assert (row["value"], row["p-value"]) == (pytest.approx(own[0], rel=1e-12), pytest.approx(own[1], rel=1e-12))


def test_goldfeld_quandt_agrees_with_r_now(needs_r):
    from simplydata._r import r_call

    r = r_call("g <- lmtest::gqtest(lm(stack.loss ~ ., datasets::stackloss)); list(f = unname(g$statistic), "
               "p = g$p.value)", packages=("lmtest",))
    assert float(np.asarray(r["f"])[0]) == pytest.approx(STACKLOSS_F, rel=1e-9)
    assert float(np.asarray(r["p"])[0]) == pytest.approx(STACKLOSS_P, rel=1e-9)


def test_rainbow_differs_from_r_only_by_where_the_middle_half_starts(needs_r):
    import statsmodels.api as sm
    from simplydata._r import r_call
    from statsmodels.stats import diagnostic as d

    table, frame = _example("school")
    with sdata.hide_answer_lines():
        got = table.check_model_of("marks", using=["hours", "sleep"], show="numbers").as_pandas()
    _, y, X = _ols(frame, "marks", ["hours", "sleep"])
    n, low = len(y), int(np.ceil(0.25 * len(y)))
    r = r_call("m <- lm(y ~ a + b); c(unname(lmtest::raintest(m)$statistic), "
               "unname(lmtest::raintest(m, center = cc)$statistic))", packages=("lmtest",), y=y, a=X[:, 1],
               b=X[:, 2], cc=0.25 + (low - 0.5) / (n - 1))
    r = np.asarray(r, dtype=float)
    value = _row(got, "Rainbow test (F)")["value"]
    assert value == pytest.approx(d.linear_rainbow(sm.OLS(y, X).fit())[0], rel=1e-12)  # the parent's number
    assert value == pytest.approx(r[1], rel=1e-9)  # R with statsmodels' start
    assert value != pytest.approx(r[0], rel=1e-3)  # R's default start, one row earlier
