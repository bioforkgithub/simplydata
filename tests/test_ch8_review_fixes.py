"""Regression tests for chapter 8 of the statistics book (multiple regression, ANOVA tables and multiple imputation).

P1  explain() with an interaction ("class * breakfast"): the line above the effects says that each effect holds the
    other columns fixed, but the effect printed for a column inside the interaction holds only where the other columns
    of the interaction are at their first group (or 0), as R's coefficients do. The printout now says where; without
    an interaction it says nothing new. The numbers themselves are unchanged (they are R lm()'s).
"""

import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


def test_an_interaction_says_where_the_effects_of_its_columns_hold(capsys):
    table = sdata.get_example("school")
    result = table.explain("marks", using=["class * breakfast"])
    out = _said(capsys)
    assert ("Note: the model has an interaction, so the effect printed for a column inside it holds only where the "
            "other columns of the interaction are at the values named here, not over all the rows: "
            '"class" where "breakfast" is "no"; "breakfast" where "class" is "blue".') in out, out
    assert "find_model_averages_of() gives the averages of a group column over the other groups." in out
    # the effects are still R lm(marks ~ class * breakfast)'s: breakfast "yes" against "no" in class blue
    assert result.get_cell_at("breakfast (yes)", "estimate") == pytest.approx(5.875, abs=1e-9)


def test_a_number_column_in_an_interaction_is_taken_at_0(capsys):
    sdata.get_example("school").explain("marks", using=["hours * breakfast"])
    out = _said(capsys)
    assert '"hours" where "breakfast" is "no"; "breakfast" where "hours" is 0.' in out, out


def test_no_interaction_no_note(capsys):
    sdata.get_example("school").explain("marks", using=["hours", "breakfast", "class"])
    assert "the model has an interaction" not in _said(capsys)


def test_a_column_with_its_interaction_but_no_main_effect_of_the_other(capsys):
    # R's rule: hours + hours:breakfast codes breakfast by its contrast, so the hours slope is the one of "no"
    sdata.get_example("school").explain("marks", using=["hours", "hours : breakfast"])
    out = _said(capsys)
    assert 'not over all the rows: "hours" where "breakfast" is "no".' in out, out



# ---------------------------------------------------------------- the fix round of chapter 8 (2026-12-15)
# P2  weights=: a row with weight 2 counts like the average of 2 rows (half the variance), not "a row whose spread is
#     half as large" (the standard deviation is 0.71 times, not half).
# P3  robust_errors="school": the t-tests and F tests are statsmodels' own cluster tests, with the number of groups - 1
#     as degrees of freedom (Cameron and Miller 2015); before, n - k, while the printout named statsmodels. The same
#     for two-way clusters (the smaller number of groups - 1).
# P4  robust_errors="in time order" and ["shop", "in time order"]: rows left out for empty cells between rows used
#     are said (their neighbours count as next-door rows); the panel form says it rests on long runs of rows, not on
#     many groups (the few-groups note of cluster errors did not fit it).
# P5  giving_outliers_less_weight="MM": robustbase::lmrob() does give a robust R squared; only rlm() gives none.
# P6  missing at random, in the method basis: whether a cell is empty has nothing to do with its own missing value.
# P7  "breakfast + hours : breakfast": each column is the slope of hours within one group, not a change.
# P8  the interaction note also names the smaller interactions inside a bigger one, and leaves out the
#     find_model_averages_of() line when the interaction has only number columns.
# P9  multiple imputation: the same seed fills in the same values whatever order the processor's sort gives ties.

def test_precision_weights_are_said_as_averages_of_rows(capsys):
    sdata.get_example("fruit").explain("price", using=["shop"], weights="count")
    out = _said(capsys)
    assert "a row with weight 2 counts like the average of 2 rows, so its variance is half as large" in out, out
    assert "spread is half as large" not in out


def _school_frame():
    import pandas as pd

    return pd.read_csv(__import__("pathlib").Path(sdata.__file__).parent / "data" / "school.csv")


def test_cluster_errors_test_with_groups_minus_1_degrees_of_freedom_as_statsmodels(capsys):
    import pandas as pd
    import statsmodels.api as sm

    df = _school_frame()
    got = sdata.get_example("school").explain("marks", using=["hours", "breakfast", "class"],
                                              robust_errors="school").as_pandas().set_index("term")
    out = _said(capsys)
    X = sm.add_constant(pd.get_dummies(df[["hours", "breakfast", "class"]], drop_first=True, dtype=float))
    want = sm.OLS(df["marks"], X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df["school"])[0]},
                                      use_t=True)
    assert want.df_resid_inference == 11
    assert got.loc["breakfast (yes)", "p-value"] == pytest.approx(want.pvalues["breakfast_yes"], rel=1e-9)
    assert got.loc["breakfast (yes)", "95 % CI low"] == pytest.approx(want.conf_int().loc["breakfast_yes", 0],
                                                                      rel=1e-9)
    assert got.loc["breakfast (yes)", "degrees of freedom"] == 11
    whole = want.f_test("class_green = class_red = 0")
    assert got.loc["class (whole column)", "p-value"] == pytest.approx(float(whole.pvalue), rel=1e-9)  # 0.086, not
    # 0.048 with df 175
    assert "t-tests and 95 % intervals with 12 - 1 = 11 degrees of freedom" in out, out


def test_two_way_cluster_errors_test_with_the_smaller_number_of_groups_minus_1(capsys):
    import numpy as np
    import pandas as pd
    import statsmodels.api as sm

    got = sdata.get_example("growth").explain("forest", using=["population"],
                                              robust_errors=["country", "year"]).as_pandas()
    df = pd.read_csv(__import__("pathlib").Path(sdata.__file__).parent / "data" / "growth.csv")
    groups = np.column_stack([pd.factorize(df["country"])[0], pd.factorize(df["year"])[0]])
    want = sm.OLS(df["forest"], sm.add_constant(df["population"])).fit(cov_type="cluster",
                                                                     cov_kwds={"groups": groups}, use_t=True)
    assert want.df_resid_inference == 3
    assert got["95 % CI low"].tolist() == pytest.approx(want.conf_int()[0].tolist(), rel=1e-9)
    assert "with 3 degrees of freedom (the smaller number of groups - 1)" in _said(capsys)


def test_time_order_errors_say_the_gaps_left_by_empty_cells(capsys):
    table = sdata.get_example("shop")
    table.keep_rows_where("shop", is_equal_to="Northgate")
    table.explain("sales", using=["customers"], robust_errors="in time order")
    out = _said(capsys)
    df = _shop_northgate()
    used = df.dropna(subset=["sales", "customers"]).index.to_numpy()
    inside = int(sum(b - a - 1 for a, b in zip(used[:-1], used[1:])))
    assert inside > 0
    assert (f"Note: {inside} rows left out for empty cells sat between rows that are used, so the rows on either "
            "side of each gap count as next-door rows here.") in out, out


def _shop_northgate():
    import pandas as pd

    df = pd.read_csv(__import__("pathlib").Path(sdata.__file__).parent / "data" / "shop.csv")
    return df[df["shop"] == "Northgate"].reset_index(drop=True)


def test_no_gap_note_without_empty_cells_between_rows(capsys):
    table = sdata.get_example("shop")
    table.keep_rows_where("shop", is_equal_to="Northgate")
    table.remove_rows_where("sales", is_empty=True)
    table.remove_rows_where("customers", is_empty=True)
    table.explain("sales", using=["customers"], robust_errors="in time order")
    assert "left out for empty cells sat between rows" not in _said(capsys)


def test_panel_newey_west_says_long_runs_not_many_groups(capsys):
    sdata.get_example("shop").explain("sales", using=["customers"], robust_errors=["shop", "in time order"],
                                      rows_back=3)
    out = _said(capsys)
    assert "cluster-robust errors need many groups" not in out, out
    assert "These errors rest on long runs of rows within each group, not on many groups; the shortest group here has" in out


def test_mm_robust_regression_names_lmrob_robust_r_squared(capsys):
    sdata.get_example("school").explain("marks", using=["hours", "sleep"], giving_outliers_less_weight="MM")
    out = _said(capsys)
    assert "R robustbase::lmrob() gives a robust R squared, which simplydata does not report" in out, out
    assert "(as R MASS::rlm())" not in out


def test_missing_at_random_is_said_by_the_missing_value_itself():
    from simplydata._method_basis import BASIS

    text = BASIS["table.explain empty_cells="].why
    assert "whether a cell is empty has nothing to do with its own missing value" in text
    assert "the other columns explain which cells are empty" not in text


def test_slopes_within_groups_are_not_called_changes(capsys):
    result = sdata.get_example("school").explain("marks", using=["breakfast", "hours : breakfast"])
    out = _said(capsys)
    assert 'hours within breakfast "no": each 1 more "hours" goes with' in out, out
    assert 'hours within breakfast "yes": each 1 more "hours" goes with' in out, out
    assert "how much the effect of one changes with the other" not in out
    # the numbers are R lm(marks ~ breakfast + hours:breakfast)'s, unchanged
    assert result.get_cell_at("hours : breakfast (no)", "estimate") == pytest.approx(3.2387, abs=1e-3)


def test_an_interaction_inside_a_bigger_one_is_named_too(capsys):
    sdata.get_example("school").explain("marks", using=["hours * breakfast * class"])
    out = _said(capsys)
    assert '"hours : breakfast" where "class" is "blue"' in out, out
    assert '"hours" where "breakfast" is "no" and "class" is "blue"' in out, out


def test_the_interaction_note_with_standardised_effects_and_a_yes_no_outcome(capsys):
    sdata.get_example("school").explain("marks", using=["hours * breakfast"], show="standardised effects")
    assert '"breakfast" where "hours" is at its average' in _said(capsys)
    sdata.get_example("school").explain("passed", using=["hours * breakfast"], outcome="yes or no")
    assert '"hours" where "breakfast" is "no"; "breakfast" where "hours" is 0' in _said(capsys)


def test_number_columns_only_no_model_averages_line(capsys):
    sdata.get_example("school").explain("marks", using=["hours * sleep"])
    out = _said(capsys)
    assert '"hours" where "sleep" is 0; "sleep" where "hours" is 0.' in out, out
    assert "find_model_averages_of() gives the averages of a group column" not in out


def test_imputation_does_not_depend_on_how_the_sort_orders_ties(monkeypatch):
    # NumPy's default sort is not stable, and orders tied values differently on different processors (AVX-512 or
    # not): the book's r was 0.241 on one computer and 0.242 on another. Here the other order is made on purpose.
    import numpy as np
    import pandas as pd

    from simplydata import _r
    from simplydata.table import imputation_more

    monkeypatch.setattr(_r, "need_r", lambda *a, **k: None)
    monkeypatch.setattr(imputation_more, "need_r", lambda *a, **k: None, raising=False)
    df = _school_frame()
    columns = {"v0": df["sleep"].to_numpy(float), "v1": df["marks"].to_numpy(float)}
    first = imputation_more.fill_in(columns, 1, "test")
    real = np.argsort

    def ties_the_other_way(a, axis=-1, kind=None, order=None):
        if kind == "stable":
            return real(a, axis=axis, kind="stable")
        a = np.asarray(a)  # sorted as before, but tied values in the reverse of their row order
        return a.shape[axis] - 1 - real(np.flip(a, axis=axis), axis=axis, kind="stable")

    monkeypatch.setattr(np, "argsort", ties_the_other_way)
    again = imputation_more.fill_in(columns, 1, "test")
    monkeypatch.setattr(np, "argsort", real)
    for a, b in zip(first, again):
        pd.testing.assert_frame_equal(a, b)
