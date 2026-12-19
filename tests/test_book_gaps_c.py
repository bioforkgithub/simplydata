"""Book gaps, batch C (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

F4  compare_averages_of(for_each_group_in=[2 or 3 columns], based_on="trimmed averages"): R WRS2::t2way / t3way; the
    pairs of two group columns stop with advice.
F5  compare_averages_of(matched_by=, based_on="trimmed averages"): R WRS2::rmanova; compare_each_pair_of(matched_by=,
    based_on="trimmed averages"): R WRS2::rmmcp with Hochberg (R p.adjust); two within columns stop with advice.
F19 the mixed design (one column within each name, one between): R WRS2::bwtrim; its pairs stop with advice.
F7  compare_averages_of(allowing_for=, based_on="trimmed averages"): R WRS2::ancova.
F18 p_value_by="bootstrap" with trimmed averages: R WRS2::yuenbt, t1waybt and ancboot (seeded).
F14/F15 find_correlation_between(test_method="hidden bell curves"): R polycor polychor / polyserial.
F13 compare_spreads_of(test_method="biggest over smallest spread"): Hartley's Fmax, R PMCMRplus::hartleyTest.

Each expected number is worked out here from R called directly (or NumPy for Hartley's ratio), never from simplydata.
"""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def one_row(result):
    found = result.as_pandas()
    assert len(found) == 1
    return found.iloc[0].to_dict()


def r(code, packages=(), **values):
    from simplydata._r import r_call

    return r_call(code, packages=packages, what="the test's own R check", _cite=False, **values)


def floats(value):
    return np.atleast_1d(np.asarray(value, dtype=float))


ORDER = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]


# ---------------------------------------------------------------------------------------------------------------- F4
def test_two_group_columns_match_wrs2_t2way(needs_r, capsys):
    table = sdata.get_example("school")
    found = table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"],
                                      based_on="trimmed averages").as_pandas()
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, a = factor(a), b = factor(b)); f <- WRS2::t2way(y ~ a * b, data = d, tr = 0.2); "
             "list(q = c(f$Qa, f$Qb, f$Qab), p = c(f$A.p.value, f$B.p.value, f$AB.p.value))", packages=("WRS2",),
             y=data["marks"].to_numpy(dtype=float), a=data["breakfast"].to_numpy(dtype=str),
             b=data["class"].to_numpy(dtype=str))
    assert len(found) == 3
    assert list(found["term"]) == ["breakfast", "class", "breakfast : class"]
    assert np.allclose(found["statistic"], floats(want["q"]), rtol=1e-9)
    assert np.allclose(found["p-value"], floats(want["p"]), rtol=1e-12)
    out = capsys.readouterr().out
    assert "WRS2::t2way" in out and "steps of 0.001" in out and "studies" in out


def test_two_group_columns_ten_percent_trim(needs_r):
    table = sdata.get_example("school")
    found = table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"],
                                      based_on="trimmed averages 10").as_pandas()
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, a = factor(a), b = factor(b)); f <- WRS2::t2way(y ~ a * b, data = d, tr = 0.1); "
             "c(f$Qa, f$Qb, f$Qab)", packages=("WRS2",), y=data["marks"].to_numpy(dtype=float),
             a=data["breakfast"].to_numpy(dtype=str), b=data["class"].to_numpy(dtype=str))
    assert len(found) == 3
    assert np.allclose(found["statistic"], floats(want), rtol=1e-9)
    assert "10 %" in found["test"][0]


def test_three_group_columns_match_wrs2_t3way(needs_r, capsys):
    table = sdata.get_example("school")
    found = table.compare_averages_of("marks", for_each_group_in=["breakfast", "class", "passed"],
                                      based_on="trimmed averages").as_pandas()
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, a = factor(a), b = factor(b), c = factor(c)); "
             "f <- WRS2::t3way(y ~ a * b * c, data = d, tr = 0.2); "
             "list(q = c(f$Qa, f$Qb, f$Qc, f$Qab, f$Qac, f$Qbc, f$Qabc), "
             "p = c(f$A.p.value, f$B.p.value, f$C.p.value, f$AB.p.value, f$AC.p.value, f$BC.p.value, f$ABC.p.value))",
             packages=("WRS2",), y=data["marks"].to_numpy(dtype=float), a=data["breakfast"].to_numpy(dtype=str),
             b=data["class"].to_numpy(dtype=str), c=data["passed"].to_numpy(dtype=str))
    assert len(found) == 7
    assert found["term"].iloc[-1] == "breakfast : class : passed"
    assert np.allclose(found["statistic"], floats(want["q"]), rtol=1e-9)
    assert np.allclose(found["p-value"], floats(want["p"]), rtol=1e-12)
    out = capsys.readouterr().out
    assert "0.001 or less" in out  # "passed" splits the marks so clearly that WRS2 gives its smallest step


@pytest.mark.parametrize("columns", [["breakfast", "class"], ["breakfast", "class", "passed"]])
def test_factorial_q_does_not_change_when_the_values_are_shifted(needs_r, columns):
    # Q does not change when every value is divided by 1000 and moved by 50000; R rounds numbers to 7 digits when
    # t2way/t3way turn the data into text, so without options(digits = 15) Q of the shifted copy is wrong
    table = sdata.get_example("school")
    plain = table.compare_averages_of("marks", for_each_group_in=columns, based_on="trimmed averages").as_pandas()
    data = table.as_pandas()
    shifted = sdata.table(data.assign(marks=data["marks"] / 1000 + 50000))
    moved = shifted.compare_averages_of("marks", for_each_group_in=columns, based_on="trimmed averages").as_pandas()
    assert len(moved) == len(plain) == (3 if len(columns) == 2 else 7)
    assert np.allclose(moved["statistic"], plain["statistic"], rtol=1e-6)


def test_group_columns_need_every_combination():
    table2 = sdata.table({"a": ["x", "x", "y", "y", "x", "x"], "b": ["p", "p", "p", "p", "q", "q"],
                          "v": [1.0, 2, 3, 4, 5, 6]})
    with pytest.raises(SimplydataError, match='a "y" and b "q" has none'):
        table2.compare_averages_of("v", for_each_group_in=["a", "b"], based_on="trimmed averages")


def test_group_columns_need_two_values_in_every_combination():
    table = sdata.table({"a": ["x", "x", "y", "y", "x", "x", "y"], "b": ["p", "p", "p", "p", "q", "q", "q"],
                         "v": [1.0, 2, 3, 4, 5, 6, 7]})
    with pytest.raises(SimplydataError, match="at least 2 values in every combination"):
        table.compare_averages_of("v", for_each_group_in=["a", "b"], based_on="trimmed averages")


def test_four_group_columns_stop():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="2 or 3 group columns"):
        table.compare_averages_of("marks", for_each_group_in=["breakfast", "class", "passed", "school"],
                                  based_on="trimmed averages")


def test_pairs_of_two_group_columns_stop_with_advice():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="within_each_group_in") as stop:
        table.compare_each_pair_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages")
    assert 'keep_rows_where("class"' in str(stop.value)


def test_group_columns_with_interval_stop():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="interval=90"):
        table.compare_averages_of("marks", for_each_group_in=["breakfast", "class"], based_on="trimmed averages",
                                  interval=90)


# ---------------------------------------------------------------------------------------------------------------- F5
def marks_wide_check(data, tr=0.2):
    return r("f <- WRS2::rmanova(y, g, b, tr = tr); list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value)",
             packages=("WRS2",), y=data["marks"].to_numpy(dtype=float), g=data["subject"].to_numpy(dtype=str),
             b=data["name"].to_numpy(dtype=str), tr=tr)


def test_repeated_trimmed_matches_wrs2_rmanova(needs_r, capsys):
    table = sdata.get_example("marks")
    found = one_row(table.compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                                              based_on="trimmed averages"))
    want = marks_wide_check(table.as_pandas())
    for name, key in (("statistic", "F"), ("degrees of freedom 1", "df1"), ("degrees of freedom 2", "df2"),
                      ("p-value", "p")):
        assert np.isclose(found[name], floats(want[key])[0], rtol=1e-9)
    data = table.as_pandas()
    for subject in ("English", "Maths", "Science"):
        values = data.loc[data["subject"] == subject, "marks"]
        assert np.isclose(found[f"trimmed average in {subject}"],
                          floats(r("mean(y, trim = 0.2)", y=values.to_numpy(dtype=float)))[0], rtol=1e-12)
    out = capsys.readouterr().out
    assert "WRS2::rmanova" in out and "sphericity" in out and "compare_each_pair_of" in out


def test_repeated_trimmed_rows_in_any_order(needs_r):
    table = sdata.get_example("marks")
    shuffled = table.as_pandas().sample(frac=1, random_state=3).reset_index(drop=True)
    found = one_row(sdata.table(shuffled).compare_averages_of("marks", for_each_group_in="subject",
                                                              matched_by="name", based_on="trimmed averages"))
    want = marks_wide_check(table.as_pandas())
    assert np.isclose(found["statistic"], floats(want["F"])[0], rtol=1e-9)


def test_repeated_trimmed_leaves_out_names_not_in_every_group(needs_r, capsys):
    data = sdata.get_example("marks").as_pandas()
    data = data[~((data["name"] == data["name"].iloc[0]) & (data["subject"] == "Maths"))].reset_index(drop=True)
    found = one_row(sdata.table(data).compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                                                          based_on="trimmed averages"))
    complete = data[data["name"] != data["name"].iloc[0]]
    want = marks_wide_check(complete)
    assert np.isclose(found["statistic"], floats(want["F"])[0], rtol=1e-9)
    assert '1 "name" left out' in capsys.readouterr().out


def test_repeated_trimmed_two_rows_in_one_group_stop():
    data = sdata.get_example("marks").as_pandas()
    data = pd.concat([data, data.iloc[[0]]], ignore_index=True)
    with pytest.raises(SimplydataError, match="more than one row"):
        sdata.table(data).compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                                              based_on="trimmed averages")


def test_within_within_stops_with_advice():
    data = sdata.get_example("marks").as_pandas()
    two = pd.concat([data.assign(term="autumn"), data.assign(term="spring", marks=data["marks"] + 1)],
                    ignore_index=True)
    with pytest.raises(SimplydataError, match="within-within") as stop:
        sdata.table(two).compare_averages_of("marks", for_each_group_in=["subject", "term"], matched_by="name",
                                             based_on="trimmed averages")
    message = str(stop.value)
    assert "keep_rows_where" in message and "afex" in message and "WRS" in message


def test_matched_pairs_match_wrs2_rmmcp_with_hochberg(needs_r, capsys):
    table = sdata.get_example("marks")
    found = table.compare_each_pair_of("marks", for_each_group_in="subject", matched_by="name",
                                       based_on="trimmed averages").as_pandas()
    data = table.as_pandas()
    want = r("f <- WRS2::rmmcp(y, g, b, tr = 0.2); c1 <- f$comp; "
             "list(i = f$fnames[c1[, 1]], j = f$fnames[c1[, 2]], d = c1[, 'psihat'], lo = c1[, 'ci.lower'], "
             "hi = c1[, 'ci.upper'], p = c1[, 'p.value'], ph = p.adjust(c1[, 'p.value'], method = 'hochberg'))",
             packages=("WRS2",), y=data["marks"].to_numpy(dtype=float), g=data["subject"].to_numpy(dtype=str),
             b=data["name"].to_numpy(dtype=str))
    assert len(found) == 3
    expected = {(str(i), str(j)): (d, lo, hi, p, ph) for i, j, d, lo, hi, p, ph in
                zip(*(np.atleast_1d(want[k]) for k in ("i", "j", "d", "lo", "hi", "p", "ph")))}
    for _, row in found.iterrows():
        key = (row["group 1"], row["group 2"])
        d, lo, hi, p, ph = expected[key] if key in expected else (-expected[key[::-1]][0], -expected[key[::-1]][2],
                                                                   -expected[key[::-1]][1], *expected[key[::-1]][3:])
        assert np.isclose(row["trimmed average of the differences"], float(d), rtol=1e-9)
        assert np.isclose(row["difference 95 % CI low"], float(lo), rtol=1e-9)
        assert np.isclose(row["difference 95 % CI high"], float(hi), rtol=1e-9)
        assert np.isclose(row["p-value"], float(p), rtol=1e-9)
        assert np.isclose(row["p-value (Hochberg)"], float(ph), rtol=1e-9)
    out = capsys.readouterr().out
    assert "Hochberg" in out and "Bonferroni" in out and "differences" in out


# ---------------------------------------------------------------------------------------------------------------- F19
def bwtrim_check(data):
    data = data.sort_values(["class", "name", "subject"])
    return r("d <- data.frame(y = y, b = factor(b), w = factor(w), id = factor(id)); "
             "f <- WRS2::bwtrim(y ~ b * w, id = id, data = d, tr = 0.2); "
             "list(q = c(f$Qa, f$Qb, f$Qab), p = c(f$A.p.value, f$B.p.value, f$AB.p.value), "
             "df2 = c(f$A.df[2], f$B.df[2], f$AB.df[2]))", packages=("WRS2",),
             y=data["marks"].to_numpy(dtype=float), b=data["class"].to_numpy(dtype=str),
             w=data["subject"].to_numpy(dtype=str), id=data["name"].to_numpy(dtype=str))


def test_mixed_trimmed_matches_wrs2_bwtrim(needs_r, capsys):
    table = sdata.get_example("marks")
    found = table.compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name",
                                      based_on="trimmed averages").as_pandas()
    want = bwtrim_check(table.as_pandas())
    assert len(found) == 3
    assert list(found["term"]) == ["class", "subject", "class : subject"]
    assert np.allclose(found["statistic"], floats(want["q"]), rtol=1e-9)
    assert np.allclose(found["p-value"], floats(want["p"]), rtol=1e-9)
    assert np.allclose(found["degrees of freedom 2"], floats(want["df2"]), rtol=1e-9)
    out = capsys.readouterr().out
    assert "WRS2::bwtrim" in out and "M-estimators" in out


def test_mixed_trimmed_shuffled_rows(needs_r):
    data = sdata.get_example("marks").as_pandas()
    shuffled = data.sample(frac=1, random_state=7).reset_index(drop=True)
    found = sdata.table(shuffled).compare_averages_of("marks", for_each_group_in=["subject", "class"],
                                                      matched_by="name", based_on="trimmed averages").as_pandas()
    want = bwtrim_check(data)
    assert len(found) == 3
    assert np.allclose(found["statistic"], floats(want["q"]), rtol=1e-9)
    assert np.allclose(found["p-value"], floats(want["p"]), rtol=1e-9)
    assert np.allclose(found["degrees of freedom 2"], floats(want["df2"]), rtol=1e-9)


def test_mixed_trimmed_unequal_groups_stop_with_advice():
    # WRS2 1.1.7 bwtrim takes every between group's size from the first group, so with unequal groups its answer
    # depends on the order of the group names (the review's probes.R); simplydata stops instead of giving it
    data = sdata.get_example("marks").as_pandas()
    first_b = data.loc[data["class"] == "B", "name"].iloc[0]
    data = data[data["name"] != first_b]  # class B has one name fewer than A and C
    with pytest.raises(SimplydataError, match="different numbers of") as stop:
        sdata.table(data).compare_averages_of("marks", for_each_group_in=["subject", "class"], matched_by="name",
                                              based_on="trimmed averages")
    message = str(stop.value)
    assert "bwtrim" in message and "afex" in message and 'keep_rows_where("class"' in message
    assert 'based_on="trimmed averages"' in message


def test_mixed_pairs_stop_with_advice():
    table = sdata.get_example("marks")
    with pytest.raises(SimplydataError, match="M-estimators"):
        table.compare_each_pair_of("marks", for_each_group_in=["subject", "class"], matched_by="name",
                                   based_on="trimmed averages")


# ---------------------------------------------------------------------------------------------------------------- F7
def ancova_check(data, function="ancova", seed=1, nboot=599):
    call = ("set.seed(seed); f <- WRS2::ancboot(y ~ g + x, data = d, tr = 0.2, nboot = nb)" if function == "ancboot"
            else "f <- WRS2::ancova(y ~ g + x, data = d, tr = 0.2)")
    return r("d <- data.frame(y = y, g = factor(g), x = x); " + call + "; "
             "list(pt = f$evalpts, d = f$trDiff, lo = f$ci.low, hi = f$ci.hi, t = f$test, p = f$p.vals, "
             "n1 = f$n1, n2 = f$n2, lv = f$faclevels)", packages=("WRS2",),
             y=data["marks"].to_numpy(dtype=float), g=data["breakfast"].to_numpy(dtype=str),
             x=data["hours"].to_numpy(dtype=float), seed=seed, nb=nboot)


def test_trimmed_ancova_matches_wrs2(needs_r, capsys):
    table = sdata.get_example("school")
    found = table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                                      based_on="trimmed averages").as_pandas()
    want = ancova_check(table.as_pandas())
    assert len(found) == len(floats(want["pt"])) == 5
    assert np.allclose(found["hours"], floats(want["pt"]), rtol=1e-12)
    for name, key in (("difference", "d"), ("difference 95 % CI low", "lo"), ("difference 95 % CI high", "hi"),
                      ("statistic", "t"), ("p-value", "p")):
        assert np.allclose(found[name], floats(want[key]), rtol=1e-9)
    first = str(np.atleast_1d(want["lv"])[0])
    assert list(found["group 1"]) == [first] * 5
    assert np.array_equal(found[f"rows close by in {first}"], floats(want["n1"]))
    out = capsys.readouterr().out
    assert "WRS2::ancova" in out and "not adjusted" in out and "at once" in out
    assert "larger group" in out and "at least 12 rows close by" in out and "R mad()" in out and "1.4826" in out


def test_trimmed_ancova_group_order_does_not_change_the_answer(needs_r):
    data = sdata.get_example("school").as_pandas()
    data = data.assign(breakfast=data["breakfast"].map({"yes": "a yes", "no": "b no"}))
    found = sdata.table(data).compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                                                  based_on="trimmed averages").as_pandas()
    want = ancova_check(data)
    assert len(found) == 5
    assert np.allclose(found["difference"], floats(want["d"]), rtol=1e-9)
    assert list(found["group 1"]) == [str(np.atleast_1d(want["lv"])[0])] * 5


def test_ancova_on_averages_points_to_explain():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match='table_of_tests="type 2"'):
        table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours")


def test_trimmed_ancova_needs_two_groups():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="2 groups"):
        table.compare_averages_of("marks", for_each_group_in="class", allowing_for="hours",
                                  based_on="trimmed averages")


def test_trimmed_ancova_too_few_rows_stops_with_the_reason(needs_r):
    table = sdata.table({"g": ["a"] * 8 + ["b"] * 8, "x": list(range(8)) * 2,
                         "y": [1.0, 3, 2, 5, 4, 6, 8, 7, 2, 2, 3, 5, 6, 5, 7, 9]})
    with pytest.raises(SimplydataError, match="at least 12 rows close by"):
        table.compare_averages_of("y", for_each_group_in="g", allowing_for="x", based_on="trimmed averages")


# ---------------------------------------------------------------------------------------------------------------- F18
def test_bootstrap_two_groups_match_wrs2_yuenbt(needs_r, capsys):
    table = sdata.get_example("school")
    found = one_row(table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages",
                                              p_value_by="bootstrap"))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(1); f <- WRS2::yuenbt(y ~ g, data = d, tr = 0.2, "
             "nboot = 599); list(t = f$test, p = f$p.value, lo = f$conf.int[1], hi = f$conf.int[2], d = f$diff)",
             packages=("WRS2",), y=data["marks"].to_numpy(dtype=float), g=data["breakfast"].to_numpy(dtype=str))
    for name, key in (("statistic", "t"), ("p-value", "p"), ("difference 95 % CI low", "lo"),
                      ("difference 95 % CI high", "hi"), ("difference", "d")):
        assert np.isclose(found[name], floats(want[key])[0], rtol=1e-12)
    assert found["p-value by"] == "bootstrap, 599 resamples, R seed 1"
    out = capsys.readouterr().out
    assert "random" in out and "set.seed(1)" in out


def test_bootstrap_other_seed_and_resamples_match_r(needs_r):
    table = sdata.get_example("school")
    found = one_row(table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages",
                                              p_value_by="bootstrap", resamples=999, with_seed=5))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(5); WRS2::yuenbt(y ~ g, data = d, tr = 0.2, "
             "nboot = 999)$p.value", packages=("WRS2",), y=data["marks"].to_numpy(dtype=float),
             g=data["breakfast"].to_numpy(dtype=str))
    assert np.isclose(found["p-value"], floats(want)[0], rtol=1e-12)
    assert found["p-value by"] == "bootstrap, 999 resamples, R seed 5"


def test_bootstrap_three_groups_match_wrs2_t1waybt(needs_r, capsys):
    table = sdata.get_example("meadow")
    found = one_row(table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages",
                                              p_value_by="bootstrap"))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(1); f <- WRS2::t1waybt(y ~ g, data = d, tr = 0.2, "
             "nboot = 599); list(F = f$test, p = f$p.value, es = f$Effect.Size)", packages=("WRS2",),
             y=data["clover"].to_numpy(dtype=float), g=data["field"].to_numpy(dtype=str))
    assert np.isclose(found["statistic"], floats(want["F"])[0], rtol=1e-12)
    assert np.isclose(found["p-value"], floats(want["p"])[0], rtol=1e-12)
    assert np.isclose(found["effect size"], floats(want["es"])[0], rtol=1e-12)
    assert "random" in capsys.readouterr().out


def test_bootstrap_ancova_matches_wrs2_ancboot(needs_r, capsys):
    table = sdata.get_example("school")
    found = table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                                      based_on="trimmed averages", p_value_by="bootstrap").as_pandas()
    # ancboot runs set.seed(2) inside linconb, so two different seeds before it give the same numbers
    want = ancova_check(table.as_pandas(), "ancboot", seed=1)
    other = ancova_check(table.as_pandas(), "ancboot", seed=12345)
    assert len(found) == 5
    for name, key in (("difference", "d"), ("difference 95 % CI low", "lo"), ("difference 95 % CI high", "hi"),
                      ("p-value", "p")):
        assert np.array_equal(floats(want[key]), floats(other[key]))
        assert np.allclose(found[name], floats(want[key]), rtol=1e-9)
    assert list(found["p-value by"]) == ["bootstrap, 599 resamples, WRS2's own seed 2"] * 5
    out = capsys.readouterr().out
    assert "set.seed(2)" in out and "with_seed= has no effect" in out
    assert "R seed 1" not in out and "set.seed(1)" not in out and "another seed gives" not in out


def test_bootstrap_ancova_with_seed_stops_as_it_has_no_effect():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="with_seed=5 has no effect") as stop:
        table.compare_averages_of("marks", for_each_group_in="breakfast", allowing_for="hours",
                                  based_on="trimmed averages", p_value_by="bootstrap", with_seed=5)
    assert "set.seed(2)" in str(stop.value) and "resamples=" in str(stop.value)


def test_bootstrap_needs_trimmed_averages():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match='p_value_by="shuffling"'):
        table.compare_averages_of("marks", for_each_group_in="breakfast", p_value_by="bootstrap")


def test_resamples_without_bootstrap_stop():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="bootstrap resamples"):
        table.compare_averages_of("marks", for_each_group_in="class", based_on="trimmed averages", resamples=999)


def test_misspelled_p_value_by_lists_every_value():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError) as stop:
        table.compare_averages_of("marks", for_each_group_in="class", based_on="trimmed averages",
                                  p_value_by="bootstrapp")
    message = str(stop.value)
    assert '"formula"' in message and '"shuffling"' in message and '"bootstrap"' in message


def test_bootstrap_with_matched_by_stops():
    table = sdata.get_example("marks")
    with pytest.raises(SimplydataError, match="one group column"):
        table.compare_averages_of("marks", for_each_group_in="subject", matched_by="name",
                                  based_on="trimmed averages", p_value_by="bootstrap")


# ---------------------------------------------------------------------------------------------------------- F14 / F15
def feedback():
    table = sdata.get_example("course_feedback")
    table.turn_into_categories(["teaching", "materials"], in_order=ORDER)
    return table


def codes(series, order):
    return series.map({v: i + 1 for i, v in enumerate(order)}).to_numpy(dtype=float)


def test_polychoric_matches_polycor(needs_r, capsys):
    table = feedback()
    found = one_row(table.find_correlation_between("teaching", "materials", test_method="hidden bell curves",
                                                   show="result table"))
    data = table.as_pandas()[["teaching", "materials"]].dropna()
    want = r("f <- polycor::polychor(x, y, ML = TRUE, std.err = TRUE); list(r = f$rho, se = sqrt(f$var[1, 1]), "
             "chisq = f$chisq, df = f$df, p = pchisq(f$chisq, f$df, lower.tail = FALSE))", packages=("polycor",),
             x=codes(data["teaching"].astype(str), ORDER), y=codes(data["materials"].astype(str), ORDER))
    for name, key in (("r", "r"), ("standard error", "se"), ("bell shape check chi-square", "chisq"),
                      ("bell shape check degrees of freedom", "df"), ("bell shape check p-value", "p")):
        assert np.isclose(found[name], floats(want[key])[0], rtol=1e-6)
    assert found["rows"] == len(data)
    assert "polychoric" in capsys.readouterr().out


def test_polyserial_and_biserial_match_polycor(needs_r):
    table = sdata.get_example("clinic")
    table.turn_into_categories("nurse_rating", in_order=["mild", "moderate", "severe"])
    data = table.as_pandas()
    r_poly = table.find_correlation_between("crp", "nurse_rating", test_method="hidden bell curves")
    want = r("polycor::polyserial(x, y, ML = TRUE)", packages=("polycor",), x=data["crp"].to_numpy(dtype=float),
             y=codes(data["nurse_rating"].astype(str), ["mild", "moderate", "severe"]))
    assert np.isclose(r_poly, floats(want)[0], rtol=1e-6)
    r_bi = table.find_correlation_between("infected", "crp", test_method="biserial")  # other name; either order
    want = r("polycor::polyserial(x, y, ML = TRUE)", packages=("polycor",), x=data["crp"].to_numpy(dtype=float),
             y=(data["infected"] == "yes").to_numpy(dtype=float))
    assert np.isclose(r_bi, floats(want)[0], rtol=1e-6)
    assert r_bi > 0  # yes counts as higher than no


def test_tetrachoric_has_no_bell_curve_check(needs_r, capsys):
    table = sdata.get_example("clinic")
    found = one_row(table.find_correlation_between("in_pain_before", "infected", test_method="tetrachoric",
                                                   show="result table"))
    data = table.as_pandas()
    want = r("polycor::polychor(x, y, ML = TRUE)", packages=("polycor",),
             x=(data["in_pain_before"] == "yes").to_numpy(dtype=float), y=(data["infected"] == "yes").to_numpy(dtype=float))
    assert np.isclose(found["r"], floats(want)[0], rtol=1e-6)
    assert found["method"].startswith("tetrachoric")
    assert np.isnan(found["bell shape check p-value"]) and np.isnan(found["bell shape check chi-square"])
    assert "0 degrees of freedom" in capsys.readouterr().out


BISERIAL_X = [0.476, -0.125, 1.096, -1.444, 1.148, -0.468, -1.006, 0.064, 1.025, 0.573, 1.847, 0.112, -0.746, 1.658,
              0.722, -1.663, 0.576, 0.473, -0.543, 1.128, -1.648, -0.314, -0.183, 1.47, -0.866, 1.527, 1.054, 1.03,
              0.84, 0.217]
BISERIAL_Y = [2, 1, 2, 1, 2, 1, 1, 1, 2, 2, 2, 2, 1, 2, 2, 1, 2, 2, 1, 2, 1, 1, 1, 2, 1, 2, 2, 2, 2, 1]


def test_hidden_bell_curves_harmless_warning_is_a_note(needs_r, capsys):
    # polyserial warns that its starting value was above 1, then finds r = 0.989 inside the limits: a usable answer
    table = sdata.table({"x": BISERIAL_X, "g": ["no" if v == 1 else "yes" for v in BISERIAL_Y]})
    found = table.find_correlation_between("x", "g", test_method="biserial")
    want = r("w <- character(0); f <- withCallingHandlers(polycor::polyserial(x, y, ML = TRUE, std.err = TRUE), "
             "warning = function(v) { w <<- c(w, conditionMessage(v)); invokeRestart('muffleWarning') }); "
             "list(r = f$rho, w = w)", packages=("polycor",), x=np.array(BISERIAL_X), y=np.array(BISERIAL_Y, float))
    assert "initial correlation inadmissible" in str(np.atleast_1d(want["w"])[0])
    assert np.isclose(found, floats(want["r"])[0], rtol=1e-6) and abs(found) < 0.999
    out = capsys.readouterr().out
    assert "Note: R polycor warned: initial correlation inadmissible" in out
    assert 'turn_into_categories("g", in_order=[...])' in out  # the order of two text values is alphabetical


def test_hidden_bell_curves_at_polycor_limit_stop(needs_r):
    # the groups split x perfectly, so polycor's search runs off past 1 and is cut back to its limit 0.9999
    table = sdata.table({"x": [float(v) for v in range(1, 21)], "g": ["low"] * 10 + ["top"] * 10})
    with pytest.raises(SimplydataError, match="limit of 0.9999") as stop:
        table.find_correlation_between("x", "g", test_method="biserial")
    assert "spearman" in str(stop.value)


def test_hidden_bell_curves_need_ordered_groups():
    table = sdata.get_example("course_feedback")
    with pytest.raises(SimplydataError, match="turn_into_categories"):
        table.find_correlation_between("teaching", "materials", test_method="hidden bell curves")


def test_hidden_bell_curves_two_number_columns_stop():
    table = sdata.get_example("clinic")
    with pytest.raises(SimplydataError, match="both columns of numbers"):
        table.find_correlation_between("crp", "procalcitonin", test_method="hidden bell curves")


def test_hidden_bell_curves_check_their_options():
    table = feedback()
    with pytest.raises(SimplydataError, match="sides="):
        table.find_correlation_between("teaching", "materials", test_method="hidden bell curves", sides=1)
    with pytest.raises(SimplydataError, match="interval"):
        table.find_correlation_between("teaching", "materials", test_method="hidden bell curves", interval=90)
    with pytest.raises(SimplydataError, match="hidden bell curves"):
        table.find_correlation_between("teaching", "materials", test_method="hiden bell curves")


# ---------------------------------------------------------------------------------------------------------------- F13
def maths():
    table = sdata.get_example("marks")
    table.keep_rows_where("subject", is_equal_to="Maths")
    return table


def test_hartley_matches_pmcmrplus_and_the_ratio_of_variances(needs_r, capsys):
    table = maths()
    found = one_row(table.compare_spreads_of("marks", for_each_group_in="class",
                                             test_method="biggest over smallest spread"))
    data = table.as_pandas()
    variances = data.groupby("class")["marks"].var(ddof=1)
    assert np.isclose(found["statistic"], variances.max() / variances.min(), rtol=1e-12)
    want = r("t <- PMCMRplus::hartleyTest(x, factor(g)); list(f = t$statistic, df = t$parameter[1], p = t$p.value)",
             packages=("PMCMRplus",), x=data["marks"].to_numpy(dtype=float), g=data["class"].to_numpy(dtype=str))
    assert np.isclose(found["statistic"], floats(want["f"])[0], rtol=1e-12)
    assert np.isclose(found["p-value"], floats(want["p"])[0], rtol=1e-12)
    assert found["degrees of freedom"] == 5
    assert "PMCMRplus::hartleyTest" in capsys.readouterr().out


def test_hartley_other_names(needs_r):
    table = maths()
    a = one_row(table.compare_spreads_of("marks", for_each_group_in="class", test_method="hartley"))
    b = one_row(table.compare_spreads_of("marks", for_each_group_in="class", test_method="Fmax"))
    assert a["statistic"] == b["statistic"]


def test_hartley_unequal_groups_stop_with_advice():
    table = maths()
    table.remove_rows_where("name", is_equal_to=table.as_pandas()["name"].iloc[0])
    with pytest.raises(SimplydataError, match="same size") as stop:
        table.compare_spreads_of("marks", for_each_group_in="class", test_method="biggest over smallest spread")
    assert "Levene" in str(stop.value)
