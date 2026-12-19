"""Book gaps, batch A (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17).

F1  show_rows_that_pull_model(show="all measures"): DFBETAS, DFFITS and the covariance ratio (statsmodels OLSInfluence;
    R influence.measures() for the other outcomes).
F3  compare_averages_of / compare_each_pair_of(based_on="trimmed averages"): R WRS2::t1way and WRS2::lincon (2 groups:
    Yuen's test, SciPy ttest_ind(trim=)).
F6  compare_before_and_after(based_on="trimmed averages"): R WRS2::yuend.
F2  find_correlation_between(allowing_for=, taken_out_of=): the semi-partial correlation, R ppcor::spcor.test().
F9  check_model_of(outcome="yes or no"): the Box-Tidwell check of a straight log-odds link (statsmodels GLM).
F11 chart.draw_share_tiles: the mosaic plot (statsmodels mosaicplot.mosaic).

Each expected number is worked out here from the parent package or R called directly, never from simplydata.
"""

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


def one_row(result):
    return result.as_pandas().iloc[0].to_dict()


def r(code, packages=(), **values):
    from simplydata._r import r_call

    return r_call(code, packages=packages, what="the test's own R check", _cite=False, **values)


# ---------------------------------------------------------------------------------------------------------------- F1
def test_all_measures_least_squares_match_statsmodels():
    import statsmodels.api as sm

    table = sdata.get_example("school")
    found = table.show_rows_that_pull_model("marks", using=["hours", "breakfast"], show="all measures").as_pandas()
    data = table.as_pandas()
    X = np.column_stack([np.ones(len(data)), data["hours"], (data["breakfast"] == "yes").astype(float)])
    fit = sm.OLS(data["marks"].to_numpy(dtype=float), X).fit()
    influence = fit.get_influence()
    assert len(found) == len(data)  # every row, not only the flagged ones
    assert list(found["row"]) == list(range(len(data)))
    for j, name in enumerate(["(intercept)", "hours", "breakfast (yes)"]):
        assert np.allclose(found[f"pull on {name}"], influence.dfbetas[:, j], rtol=1e-9, atol=1e-12)
    assert np.allclose(found["pull on own prediction"], influence.dffits[0], rtol=1e-9, atol=1e-12)
    assert np.allclose(found["pull on errors"], influence.cov_ratio, rtol=1e-9, atol=1e-12)
    assert np.allclose(found["Cook's distance"], influence.cooks_distance[0], rtol=1e-9, atol=1e-12)


def test_all_measures_say_the_cut_offs(capsys):
    table = sdata.get_example("school")
    table.show_rows_that_pull_model("marks", using=["hours", "breakfast"], show="all measures")
    out = capsys.readouterr().out
    n, p = 180, 3
    assert f"2 / sqrt({n})" in out and f"2 * sqrt({p} / {n})" in out and f"3 * {p} / {n}" in out
    assert "DFBETAS" in out and "DFFITS" in out and "covariance ratio" in out


def test_all_measures_yes_or_no_match_r(needs_r):
    table = sdata.get_example("school")
    found = table.show_rows_that_pull_model("passed", using=["hours"], outcome="yes or no",
                                            show="all measures").as_pandas()
    data = table.as_pandas()
    y = (data["passed"] == "yes").astype(float).to_numpy()
    want = r("m <- glm(y ~ x, family = binomial); i <- influence.measures(m)$infmat; "
             "list(b0 = unname(i[, 1]), b1 = unname(i[, 2]), f = unname(i[, 3]), c = unname(i[, 4]))",
             y=y, x=data["hours"].to_numpy(dtype=float))
    assert np.allclose(found["pull on (intercept)"], want["b0"], rtol=1e-7)
    assert np.allclose(found["pull on hours"], want["b1"], rtol=1e-7)
    assert np.allclose(found["pull on own prediction"], want["f"], rtol=1e-7)
    assert np.allclose(found["pull on errors"], want["c"], rtol=1e-7)


def test_all_measures_stop_with_grouped_by():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="one row at a time"):
        table.show_rows_that_pull_model("marks", using=["hours"], grouped_by="school", show="all measures")


def test_show_value_is_checked():
    table = sdata.get_example("school")
    with pytest.raises(SimplydataError, match="all measures"):
        table.show_rows_that_pull_model("marks", using=["hours"], show="everything")


# ---------------------------------------------------------------------------------------------------------------- F3
def meadow():
    return sdata.get_example("meadow")


def test_trimmed_averages_three_groups_match_wrs2_t1way(needs_r, capsys):
    table = meadow()
    found = one_row(table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages"))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(1); f <- WRS2::t1way(y ~ g, data = d, tr = 0.2); "
             "list(F = f$test, df1 = f$df1, df2 = f$df2, p = f$p.value, es = f$effsize)", packages=("WRS2",),
             y=data["clover"].to_numpy(dtype=float), g=data["field"].to_numpy(dtype=str))
    assert np.isclose(found["statistic"], float(want["F"][0]), rtol=1e-9)
    assert np.isclose(found["degrees of freedom 1"], float(want["df1"][0]), rtol=1e-9)
    assert np.isclose(found["degrees of freedom 2"], float(want["df2"][0]), rtol=1e-9)
    assert np.isclose(found["p-value"], float(want["p"][0]), rtol=1e-9)
    assert np.isclose(found["effect size"], float(want["es"][0]), rtol=1e-9)
    out = capsys.readouterr().out
    assert "WRS2::t1way" in out and "20 %" in out and "studies" in out


def test_trimmed_averages_ten_percent(needs_r):
    table = meadow()
    found = one_row(table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages 10"))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(1); WRS2::t1way(y ~ g, data = d, tr = 0.1)$test",
             packages=("WRS2",), y=data["clover"].to_numpy(dtype=float), g=data["field"].to_numpy(dtype=str))
    assert np.isclose(found["statistic"], float(np.atleast_1d(want)[0]), rtol=1e-9)
    assert "10 %" in found["test"]


def test_trimmed_averages_two_groups_are_yuens_test():
    from scipy import stats

    table = sdata.get_example("school")
    found = one_row(table.compare_averages_of("marks", for_each_group_in="breakfast", based_on="trimmed averages"))
    data = table.as_pandas()
    a, b = (data.loc[data["breakfast"] == g, "marks"].to_numpy(dtype=float) for g in ("no", "yes"))
    want = stats.ttest_ind(a, b, trim=0.2, equal_var=False)
    assert np.isclose(found["statistic"], want.statistic, rtol=1e-12)
    assert np.isclose(found["p-value"], want.pvalue, rtol=1e-12)
    assert found["test"].startswith("Yuen's test")


def test_trimmed_averages_check_their_options():
    table = meadow()
    with pytest.raises(SimplydataError, match="trimmed averages"):
        table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages",
                                  test_method="welch anova")
    with pytest.raises(SimplydataError, match="trimmed averages"):
        table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages 60")
    with pytest.raises(SimplydataError, match="shuffling"):
        table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed averages",
                                  p_value_by="shuffling")


def test_trimmed_averages_tiny_group_stops_with_advice():
    table = sdata.table({"g": ["a", "a", "a", "b", "b", "b", "c"], "y": [1.0, 2, 3, 4, 5, 6, 7]})
    with pytest.raises(SimplydataError, match="at least 2 values"):
        table.compare_averages_of("y", for_each_group_in="g", based_on="trimmed averages")


def test_trimmed_averages_flat_groups_stop_with_advice(needs_r):
    table = sdata.table({"g": ["a"] * 4 + ["b"] * 4 + ["c"] * 4, "y": [1.0] * 4 + [2.0] * 4 + [3.0] * 4})
    with pytest.raises(SimplydataError, match="same"):
        table.compare_averages_of("y", for_each_group_in="g", based_on="trimmed averages")


def test_trimmed_pairs_match_wrs2_lincon_and_say_hochberg(needs_r, capsys):
    table = meadow()
    found = table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages").as_pandas()
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); h <- WRS2::lincon(y ~ g, data = d, tr = 0.2)$comp; "
             "n <- WRS2::lincon(y ~ g, data = d, tr = 0.2, method = 'none')$comp; "
             "list(d = unname(h[, 3]), lo = unname(h[, 4]), hi = unname(h[, 5]), p = unname(n[, 6]), "
             "ph = unname(h[, 6]))", packages=("WRS2",),
             y=data["clover"].to_numpy(dtype=float), g=data["field"].to_numpy(dtype=str))
    assert np.allclose(found["difference"], want["d"], rtol=1e-9)
    assert np.allclose(found["difference 95 % CI low"], want["lo"], rtol=1e-9)
    assert np.allclose(found["difference 95 % CI high"], want["hi"], rtol=1e-9)
    assert np.allclose(found["p-value"], want["p"], rtol=1e-9)
    assert np.allclose(found["p-value (Hochberg)"], want["ph"], rtol=1e-9)
    out = capsys.readouterr().out
    assert "Hochberg" in out and "Holm" in out  # it says the adjustment differs from the sibling default


def test_trimmed_pairs_check_their_options():
    table = meadow()
    with pytest.raises(SimplydataError, match="trimmed averages"):
        table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages",
                                   test_method="tukey")
    with pytest.raises(SimplydataError, match="95"):
        table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages", interval=90)


# ---------------------------------------------------------------------------------------------------------------- F6
def test_trimmed_before_and_after_matches_wrs2_yuend(needs_r, capsys):
    table = sdata.get_example("clinic")
    found = one_row(table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages"))
    data = table.as_pandas()[["pain_week_0", "pain_week_4"]].dropna()
    want = r("f <- WRS2::yuend(a, b, tr = 0.2); list(t = f$test, p = f$p.value, df = f$df, diff = f$diff, "
             "lo = f$conf.int[1], hi = f$conf.int[2], es = f$effsize)", packages=("WRS2",),
             a=data["pain_week_4"].to_numpy(dtype=float), b=data["pain_week_0"].to_numpy(dtype=float))
    assert np.isclose(found["statistic"], float(want["t"][0]), rtol=1e-9)
    assert np.isclose(found["p-value"], float(want["p"][0]), rtol=1e-9)
    assert np.isclose(found["degrees of freedom"], float(want["df"][0]), rtol=1e-9)
    assert np.isclose(found["difference in trimmed averages"], float(want["diff"][0]), rtol=1e-9)
    assert np.isclose(found["difference in trimmed averages 95 % CI low"], float(want["lo"][0]), rtol=1e-9)
    assert np.isclose(found["effect size"], float(want["es"][0]), rtol=1e-9)
    assert "WRS2::yuend" in capsys.readouterr().out


def test_trimmed_before_and_after_check_their_options():
    table = sdata.get_example("clinic")
    with pytest.raises(SimplydataError, match="two-sided"):
        table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages", sides=1,
                                       higher="after")
    with pytest.raises(SimplydataError, match="95"):
        table.compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed averages", interval=90)


# ---------------------------------------------------------------------------------------------------------------- F2
def maths():
    table = sdata.get_example("marks")
    table.keep_rows_where("subject", is_equal_to="Maths")
    return table


def test_semi_partial_matches_ppcor_spcor(needs_r, capsys):
    table = maths()
    found = one_row(table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="marks",
                                                   show="result table"))
    data = table.as_pandas()
    x, y, z = (data[c].to_numpy(dtype=float) for c in ("hours", "marks", "height"))
    want = r("s <- ppcor::spcor.test(x, y, z); list(r = s$estimate, p = s$p.value)", packages=("ppcor",), x=x, y=y, z=z)
    assert np.isclose(found["r"], float(want["r"][0]), rtol=1e-9)
    assert np.isclose(found["p-value"], float(want["p"][0]), rtol=1e-9)
    # the independent check: the correlation of hours with what is left of marks once height is taken out (R lm)
    left = r("cor(x, resid(lm(y ~ z)))", x=x, y=y, z=z)
    assert np.isclose(found["r"], float(np.atleast_1d(left)[0]), rtol=1e-9)
    assert "spcor.test" in capsys.readouterr().out


def test_semi_partial_taken_out_of_the_first_column(needs_r):
    table = maths()
    r_found = table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="hours")
    data = table.as_pandas()
    x, y, z = (data[c].to_numpy(dtype=float) for c in ("hours", "marks", "height"))
    left = r("cor(y, resid(lm(x ~ z)))", x=x, y=y, z=z)
    assert np.isclose(r_found, float(np.atleast_1d(left)[0]), rtol=1e-9)


def test_taken_out_of_checks():
    table = maths()
    with pytest.raises(SimplydataError, match="allowing_for="):
        table.find_correlation_between("hours", "marks", taken_out_of="marks")
    with pytest.raises(SimplydataError, match="one of the two columns"):
        table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="height")


# ---------------------------------------------------------------------------------------------------------------- F9
def test_box_tidwell_rows_match_statsmodels_glm():
    import statsmodels.api as sm

    table = sdata.get_example("school")
    found = table.check_model_of("passed", using=["hours", "sleep"], outcome="yes or no", show="numbers").as_pandas()
    rows = found[found["check"] == "Box-Tidwell test of a straight log-odds link"].set_index("term")
    data = table.as_pandas()[["passed", "hours", "sleep"]].dropna()
    h, s = data["hours"].to_numpy(dtype=float), data["sleep"].to_numpy(dtype=float)
    X = np.column_stack([np.ones(len(h)), h, s, h * np.log(h), s * np.log(s)])
    y = (data["passed"] == "yes").to_numpy(dtype=float)
    fit = sm.GLM(y, X, family=sm.families.Binomial()).fit()
    assert np.isclose(rows.loc["hours", "value"], fit.tvalues[3], rtol=1e-8)
    assert np.isclose(rows.loc["hours", "p-value"], fit.pvalues[3], rtol=1e-8)
    assert np.isclose(rows.loc["sleep", "value"], fit.tvalues[4], rtol=1e-8)
    assert np.isclose(rows.loc["sleep", "p-value"], fit.pvalues[4], rtol=1e-8)


def test_box_tidwell_skips_columns_with_zero(capsys):
    table = sdata.get_example("school")
    table.check_model_of("passed", using=["hours", "days_absent"], outcome="yes or no")
    out = capsys.readouterr().out
    assert "Box-Tidwell" in out and '"days_absent"' in out and "0 or below" in out


def test_box_tidwell_large_p_values_are_no_proof_of_a_straight_link(capsys):
    # A large p-value is never proof: the line once said "no column bends", as if the data showed it.
    sdata.get_example("school").check_model_of("passed", using=["hours", "sleep"], outcome="yes or no")
    out = capsys.readouterr().out
    assert "no column bends" not in out
    assert "no clear sign that any column bends on the log-odds scale" in out
    assert "only that the data cannot tell" in out


def test_box_tidwell_not_for_numbers():
    table = sdata.get_example("school")
    found = table.check_model_of("marks", using=["hours"], show="numbers").as_pandas()
    assert "Box-Tidwell test of a straight log-odds link" not in set(found["check"])


# ---------------------------------------------------------------------------------------------------------------- F11
def tiles_of(chart):
    from matplotlib.patches import Rectangle

    fig = chart.as_matplotlib()
    return [p for p in fig.axes[0].patches if isinstance(p, Rectangle) and p.get_width() > 0 and p.get_height() > 0]


def test_share_tiles_widths_and_heights_follow_the_shares():
    table = sdata.get_example("clinic")
    chart = sdata.chart(table)
    chart.draw_share_tiles(x="ward", colour="infected")
    tiles = tiles_of(chart)
    data = table.as_pandas()[["ward", "infected"]].dropna()
    counts = pd.crosstab(data["ward"], data["infected"])
    assert len(tiles) == counts.size
    by_x = {}
    for p in tiles:
        by_x.setdefault(round(p.get_x(), 9), []).append(p)
    widths = np.array([cols[0].get_width() for _, cols in sorted(by_x.items())])
    want = counts.sum(axis=1).to_numpy() / counts.to_numpy().sum()
    assert np.allclose(widths / widths.sum(), want, rtol=1e-9)
    for (_, cols), (_, row) in zip(sorted(by_x.items()), counts.iterrows()):
        heights = np.array([p.get_height() for p in sorted(cols, key=lambda p: p.get_y())])
        assert np.allclose(np.sort(heights / heights.sum()), np.sort(row.to_numpy() / row.sum()), rtol=1e-9)


def test_share_tiles_need_two_group_columns():
    chart = sdata.chart(sdata.get_example("clinic"))
    with pytest.raises(SimplydataError, match="colour="):
        chart.draw_share_tiles(x="ward")
    with pytest.raises(SimplydataError, match="draw_one_chart_for_each_group_in"):
        chart.draw_share_tiles(x=["ward", "age_group"], colour="infected")
    with pytest.raises(SimplydataError, match="group column"):
        chart.draw_share_tiles(x="ward", colour="red")


# ------------------------------------------------------------------------------------- fix round after the review
def eurosoccer():
    found = r("d <- WRS2::eurosoccer; list(y = d$GoalsGame, g = as.character(d$League))", packages=("WRS2",))
    return sdata.table({"League": [str(v) for v in found["g"]], "GoalsGame": np.asarray(found["y"], dtype=float)})


def test_trimmed_averages_effect_size_interval_matches_wrs2_default_alpha(needs_r, capsys):
    """WRS2 rounds alpha / 2 * nboot to pick the bootstrap percentile, so alpha must be exactly 0.05 (1 - 95 / 100
    is 0.050000000000000044 and picks another percentile)."""
    table = eurosoccer()
    found = one_row(table.compare_averages_of("GoalsGame", for_each_group_in="League", based_on="trimmed averages"))
    data = table.as_pandas()
    want = r("d <- data.frame(y = y, g = factor(g)); set.seed(1); f <- WRS2::t1way(y ~ g, data = d, tr = 0.2); "
             "list(es = f$effsize, lo = f$effsize_ci[1], hi = f$effsize_ci[2])", packages=("WRS2",),
             y=data["GoalsGame"].to_numpy(dtype=float), g=data["League"].to_numpy(dtype=str))
    assert np.isclose(found["effect size"], float(want["es"][0]), rtol=1e-9)
    assert np.isclose(found["effect size 95 % CI low"], float(want["lo"][0]), rtol=1e-9)
    assert np.isclose(found["effect size 95 % CI high"], float(want["hi"][0]), rtol=1e-9)
    out = capsys.readouterr().out
    # the groups differ in size, so the printout says the effect size moves with the seed
    assert "with groups of different sizes WRS2 averages it over random subsamples of the bigger groups, so it " \
           "moves a little with with_seed=." in out


def test_trimmed_averages_equal_groups_say_nothing_of_subsamples(needs_r, capsys):
    table = sdata.table({"g": list("aaaaaabbbbbbcccccc"), "y": [1.0, 2, 3, 4, 5, 9, 2, 3, 5, 6, 7, 8, 4, 5, 6, 7, 8, 12]})
    table.compare_averages_of("y", for_each_group_in="g", based_on="trimmed averages")
    assert "subsamples" not in capsys.readouterr().out


FLAT_TEXT = ("The values of at least one group are all the same once the lowest and highest 20 % are set aside (a "
             "Winsorised spread of 0, often from tied values), so WRS2 cannot work out the standard error. Use a "
             'smaller trim, such as based_on="trimmed averages 10", or based_on="ranks".')


def test_trimmed_flat_stop_keeps_its_capitals(needs_r):
    table = sdata.table({"g": list("aaaaabbbbbccccc"), "y": [1.0, 5, 5, 5, 9, 2, 3, 5, 6, 7, 1, 4, 4, 4, 8]})
    with pytest.raises(SimplydataError) as pairs_stop:
        table.compare_each_pair_of("y", for_each_group_in="g", based_on="trimmed averages")
    with pytest.raises(SimplydataError) as anova_stop:
        table.compare_averages_of("y", for_each_group_in="g", based_on="trimmed averages")
    assert FLAT_TEXT in str(pairs_stop.value)
    assert FLAT_TEXT in str(anova_stop.value)


def test_trimmed_pairs_with_a_group_of_two_give_the_true_reason(needs_r):
    table = sdata.table({"g": list("aaaaabbbbbcc"), "y": [1.0, 2, 3, 4, 9, 2, 3, 5, 6, 7, 1, 5]})
    with pytest.raises(SimplydataError) as stop:
        table.compare_each_pair_of("y", for_each_group_in="g", based_on="trimmed averages")
    assert ("R WRS2::lincon stopped: its intervals that hold for all the pairs at once (the studentized maximum "
            "modulus) need at least 2 degrees of freedom for each pair, and these come from the values left once the "
            'lowest and highest 20 % of each group are set aside. Group "c" keeps only 2 values, too few. Use '
            'based_on="ranks" or leave out the small group.') in str(stop.value)
    assert "tied" not in str(stop.value)


def test_semi_partial_squared_share_only_for_pearson(needs_r, capsys):
    table = maths()
    table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="hours")
    assert ('Squared, it is the share of "marks" that "hours" explains on top of "height". A correlation'
            in capsys.readouterr().out)
    for method in ("spearman", "kendall"):
        table.find_correlation_between("hours", "marks", allowing_for="height", taken_out_of="hours",
                                       test_method=method)
        assert "Squared" not in capsys.readouterr().out


def test_trimmed_pairs_name_the_default_pair_tests_and_the_interval_method(needs_r, capsys):
    meadow().compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed averages")
    out = capsys.readouterr().out
    assert "(the default pair tests of compare_each_pair_of use Holm's method, which is a little more cautious)" in out
    assert ("they come from another method (the studentized maximum modulus), so an interval can leave out 0 while "
            "the adjusted p-value is 0.05 or above.") in out


def test_trimmed_share_below_one_percent_stops_with_advice():
    table = meadow()
    for word, args in (("compare_averages_of", ("clover",)), ("compare_each_pair_of", ("clover",))):
        with pytest.raises(SimplydataError) as stop:
            getattr(table, word)(*args, for_each_group_in="field", based_on="trimmed averages 0.1")
        assert 'Did you mean based_on="trimmed averages 10" (10 %)?' in str(stop.value)
    with pytest.raises(SimplydataError, match='trimmed averages 10'):
        sdata.get_example("clinic").compare_before_and_after("pain_week_0", "pain_week_4",
                                                             based_on="trimmed averages 0.1")


def test_misspelled_based_on_lists_trimmed_averages():
    table = meadow()
    with pytest.raises(SimplydataError) as averages:
        table.compare_averages_of("clover", for_each_group_in="field", based_on="trimmed means")
    with pytest.raises(SimplydataError) as pairs:
        table.compare_each_pair_of("clover", for_each_group_in="field", based_on="trimmed means")
    with pytest.raises(SimplydataError) as before_after:
        sdata.get_example("clinic").compare_before_and_after("pain_week_0", "pain_week_4", based_on="trimmed means")
    assert 'You can use: "averages", "ranks", "trimmed averages"' in str(averages.value)
    assert 'You can use: "averages", "ranks", "percents", "trimmed averages"' in str(pairs.value)
    assert 'You can use: "averages", "ranks", "trimmed averages"' in str(before_after.value)


def test_box_tidwell_under_separation_gives_no_answer(capsys):
    x = np.random.default_rng(3).uniform(0.5, 5, 80)
    table = sdata.table({"y": np.where(x > 2.5, "yes", "no"), "x": x})
    found = table.check_model_of("y", using=["x"], outcome="yes or no", show="numbers").as_pandas()
    out = capsys.readouterr().out
    assert "Note: the Box-Tidwell check cannot be worked out here: once each column times its log is added" in out
    assert "no clear sign that any column bends" not in out
    assert "Box-Tidwell test of a straight log-odds link" not in set(found["check"])


def test_share_tiles_match_each_group_by_its_label_and_legend_colour():
    """First-seen order that is not alphabetical, and an empty cell (c has no "no"): each column found by its tick
    label, each tile by its legend colour."""
    data = pd.DataFrame({"x": ["b", "b", "a", "a", "a", "c"], "k": ["no", "yes", "yes", "yes", "no", "yes"]})
    chart = sdata.chart(sdata.table(data))
    chart.draw_share_tiles(x="x", colour="k")
    ax = chart.as_matplotlib().axes[0]
    keys = {t.get_text(): tuple(h.get_facecolor()) for t, h in zip(ax.get_legend().get_texts(),
                                                                    ax.get_legend().legend_handles)}
    names = {round(p, 9): t.get_text() for p, t in zip(ax.get_xticks(), ax.get_xticklabels())}
    columns = {}
    for tile in tiles_of(chart):
        columns.setdefault(names[round(tile.get_x() + tile.get_width() / 2, 9)], []).append(tile)
    counts = pd.crosstab(data["x"], data["k"])
    total = sum(tiles[0].get_width() for tiles in columns.values())
    for group, row in counts.iterrows():
        tiles = columns[group]
        assert np.isclose(tiles[0].get_width() / total, row.sum() / counts.to_numpy().sum(), rtol=1e-9)
        height = sum(t.get_height() for t in tiles)
        for kind, n in row.items():
            mine = [t.get_height() for t in tiles if tuple(t.get_facecolor()) == keys[kind]]
            assert np.isclose((mine[0] if mine else 0.0) / height, n / row.sum(), rtol=1e-9)
