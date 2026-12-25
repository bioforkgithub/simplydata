"""Reflex sweep fixes, part a (table summaries, tests, correlations, models): each fix that needs no new name.

Each test failed on origin/main 8391c39 and passes after its fix. The rank in each comment is the rank in the reflex
sweep's findings."""
import pytest

import simplydata as sdata
from simplydata._errors import MissingWordError

ENGINES = [False, True]


def _marks(fast=False):
    with sdata.hide_answer_lines():
        table = sdata.get_example("marks")
        return sdata.table(table.as_pandas(), fast=fast)


# ---------------------------------------------------------------- rank 8: test_method= capitals do not matter
@pytest.mark.parametrize("fast", ENGINES)
def test_test_method_capitals_do_not_matter_in_correlation(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.find_correlation_between("marks", "hours", test_method="Pearson")
        want = table.find_correlation_between("marks", "hours", test_method="pearson")
    assert got == want


@pytest.mark.parametrize("fast", ENGINES)
def test_test_method_capitals_do_not_matter_in_compare_averages(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.compare_averages_of("marks", for_each_group_in="subject", test_method="ANOVA").as_pandas()
        want = table.compare_averages_of("marks", for_each_group_in="subject", test_method="anova").as_pandas()
    assert got.equals(want)


# ---------------------------------------------------------------- ranks 10, 32, 64: pointers by analogy
@pytest.mark.parametrize("guess, said", [
    ("find_minimum_of", 'table.find_smallest_of("marks"'),
    ("find_maximum_of", 'table.find_biggest_of("marks"'),
    ("find_first_of", 'show=["first"]'),
    ("find_last_of", 'show=["last"]'),
    ("find_skewness_of", 'show=["skewness"]'),
    ("find_kurtosis_of", 'show=["kurtosis"]'),
    ("find_standard_error_of", 'show=["standard error"]'),
    ("find_quartiles_of", 'show=["percentile 25", "median", "percentile 75"]'),
    ("find_interquartile_range_of", 'show=["interquartile range"]'),
    ("find_coefficient_of_variation_of", 'show=["coefficient of variation"]'),
])
def test_find_words_guessed_by_analogy_point_to_the_word(guess, said):
    with pytest.raises(MissingWordError) as info:
        getattr(sdata.get_example("marks"), guess)
    assert "In simplydata this is table." in str(info.value) and said in str(info.value), str(info.value)


def test_the_find_pointers_run():
    table = _marks()
    with sdata.hide_answer_lines():
        first = table.find_summary_of("marks", show=["first"], for_each_group_in="class")
        assert first.get_column_names() == ["class", "column", "first"]  # group first (owner, 2026-12-02, rank 7)
        table.find_summary_of("marks", show=["percentile 25", "median", "percentile 75", "skewness", "kurtosis",
                                             "standard error", "interquartile range", "coefficient of variation"])
        assert len(table.keep_first_rows(1, for_each_group_in="class")) == 3


# ---------------------------------------------------------------- rank 12: two group columns point to explain()
def test_compare_averages_of_two_group_columns_points_to_explain():
    table = _marks()
    with pytest.raises(sdata.SimplydataError) as info:
        table.compare_averages_of("marks", for_each_group_in=["class", "subject"])
    said = str(info.value)
    pointed = 'table.explain("marks", using=["class", "subject"], table_of_tests="type 2")'
    assert pointed in said, said
    with sdata.hide_answer_lines():
        result = table.explain("marks", using=["class", "subject"], table_of_tests="type 2")
    assert len(result) > 0


# ---------------------------------------------------------------- ranks 25, 67: the default said out loud
SD_NOTE = "Divided by n - 1 (the sample standard deviation"
LINEAR_NOTE = "the linear rule of NumPy, pandas and R quantile(type = 7)"


@pytest.mark.parametrize("fast", ENGINES)
def test_standard_deviation_says_it_divides_by_n_minus_1(fast, capsys):
    table = _marks(fast)
    capsys.readouterr()
    got = table.find_standard_deviation_of("marks")
    assert got == pytest.approx(table.as_pandas()["marks"].std(ddof=1))
    assert SD_NOTE in capsys.readouterr().out
    table.find_standard_deviation_of("marks", for_each_group_in="class")
    assert SD_NOTE in capsys.readouterr().out
    table.get_column("marks").find_standard_deviation()
    assert SD_NOTE in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_percentile_says_how_in_between_values_are_worked_out(fast, capsys):
    table = _marks(fast)
    capsys.readouterr()
    got = table.find_percentile_of("marks", 90)
    assert got == pytest.approx(table.as_pandas()["marks"].quantile(0.9))
    assert LINEAR_NOTE in capsys.readouterr().out
    table.get_column("marks").find_percentile(90)
    assert LINEAR_NOTE in capsys.readouterr().out


# ---------------------------------------------------------------- rank 35: with_totals= on the other find_ words
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, extra, aggfunc", [
    ("find_median_of", (), "median"), ("find_smallest_of", (), "min"), ("find_biggest_of", (), "max"),
    ("find_standard_deviation_of", (), "std"), ("find_percentile_of", (90,), lambda v: v.quantile(0.9)),
])
def test_with_totals_works_with_across_as_on_find_average_of(fast, word, extra, aggfunc):
    import pandas as pd

    table = _marks(fast)
    df = table.as_pandas()
    with sdata.hide_answer_lines():
        got = getattr(table, word)("marks", *extra, for_each_group_in="class", across="subject",
                                   with_totals=True).as_pandas()
    want = pd.pivot_table(df, values="marks", index="class", columns="subject", aggfunc=aggfunc, margins=True,
                          margins_name="(total)")
    assert list(got.columns) == ["class", *want.columns]
    assert got["class"].tolist() == want.index.tolist()
    for c in want.columns:
        assert got[c].tolist() == pytest.approx(want[c].tolist(), rel=1e-12)


# ---------------------------------------------------------------- rank 20: fit_line(for_each_group_in=)
@pytest.mark.parametrize("fast", ENGINES)
def test_fit_line_for_each_group_is_lm_on_each_group(fast):
    import statsmodels.formula.api as smf

    table = _marks(fast)
    df = table.as_pandas()
    with sdata.hide_answer_lines():
        got = table.fit_line(x="hours", y="marks", for_each_group_in="class").as_pandas()
        whole = table.fit_line(x="hours", y="marks").as_pandas()
    assert list(got.columns) == ["class", *whole.columns]
    assert got["class"].tolist() == ["A", "A", "B", "B", "C", "C"]  # one row per term in each group (names #2)
    slopes = got[got["term"] == "hours"].reset_index(drop=True)
    intercepts = got[got["term"] == "(intercept)"].reset_index(drop=True)
    for i, (name, part) in enumerate(df.groupby("class")):
        fit = smf.ols("marks ~ hours", data=part).fit()
        low, high = fit.conf_int().loc["hours"]
        assert slopes["estimate"][i] == pytest.approx(fit.params["hours"], rel=1e-10)
        assert intercepts["estimate"][i] == pytest.approx(fit.params["Intercept"], rel=1e-10)
        assert (slopes["95 % CI low"][i], slopes["95 % CI high"][i]) == pytest.approx((low, high), rel=1e-10)
        assert slopes["p-value"][i] == pytest.approx(fit.pvalues["hours"], rel=1e-8)
        assert slopes["R squared"][i] == pytest.approx(fit.rsquared, rel=1e-10)
        assert got["rows"][i] == len(part)


def test_fit_line_for_each_group_refuses_other_lines():
    with pytest.raises(sdata.SimplydataError, match="for_each_group_in= works with the least-squares line"):
        _marks().fit_line(x="hours", y="marks", for_each_group_in="class", test_method="theil-sen")


# ---------------------------------------------------------------- rank 30: find_total_of(weights=)
@pytest.mark.parametrize("fast", ENGINES)
def test_find_total_of_takes_weights_as_find_average_of(fast):
    table = _marks(fast)
    df = table.as_pandas()
    with sdata.hide_answer_lines():
        one = table.find_total_of("marks", weights="hours")
        each = table.find_total_of("marks", weights="hours", for_each_group_in="class").as_pandas()
    assert one == pytest.approx((df["marks"] * df["hours"]).sum(), rel=1e-12)
    want = (df["marks"] * df["hours"]).groupby(df["class"]).sum()
    assert list(each.columns) == ["class", "marks"]
    assert each["marks"].tolist() == pytest.approx(want.tolist(), rel=1e-12)


# ---------------------------------------------------------------- rank 51: find_percent_of_rows_where(interval=)
@pytest.mark.parametrize("fast", ENGINES)
def test_percent_of_rows_takes_the_interval_level(fast, capsys):
    from scipy import stats
    from statsmodels.stats.proportion import proportion_confint

    table = _marks(fast)
    df = table.as_pandas()
    capsys.readouterr()
    hits, rows = int((df["marks"] > 60).sum()), len(df)
    assert table.find_percent_of_rows_where("marks", is_above=60, interval=90) == pytest.approx(hits * 100 / rows)
    ci = stats.binomtest(hits, rows).proportion_ci(confidence_level=0.90, method="exact")
    assert f"90 % CI {ci.low * 100:.1f} % to {ci.high * 100:.1f} %" in capsys.readouterr().out
    with sdata.hide_answer_lines():
        got = table.find_percent_of_rows_where("marks", is_above=60, for_each_group_in="class", interval=90,
                                               interval_by="wilson").as_pandas()
    assert list(got.columns) == ["class", "matching rows", "rows", "percent", "percent 90 % CI low",
                                 "percent 90 % CI high"]
    for i, (_, part) in enumerate(df.groupby("class")):
        low, high = proportion_confint(int((part["marks"] > 60).sum()), len(part), alpha=0.10, method="wilson")
        assert (got["percent 90 % CI low"][i], got["percent 90 % CI high"][i]) == pytest.approx((low * 100, high * 100))


def test_percent_of_a_total_refuses_an_interval_level():
    with pytest.raises(sdata.SimplydataError, match="Leave out interval="):
        _marks().find_percent_of_rows_where("marks", for_each_group_in="class", interval=90)


# ---------------------------------------------------------------- rank 48: count_different_values_in(across=)
@pytest.mark.parametrize("fast", ENGINES)
def test_count_different_values_in_takes_across_as_pandas_pivot_table_nunique(fast):
    import pandas as pd

    base = _marks().as_pandas()
    base.loc[[0, 5], "name"] = None  # an empty cell is not counted, as pandas nunique()
    with sdata.hide_answer_lines():
        table = sdata.table(base, fast=fast)
        got = table.count_different_values_in("name", for_each_group_in="class", across="subject").as_pandas()
    want = pd.pivot_table(base, values="name", index="class", columns="subject", aggfunc="nunique")
    assert list(got.columns) == ["class", *want.columns]
    assert got["class"].tolist() == want.index.tolist()
    for c in want.columns:
        assert got[c].tolist() == want[c].tolist()


# ---------------------------------------------------------------- rank 4: no column means every number column
# owner's decision 2026-12-02 (rank 4): as find_average_of() and find_total_of() with no column
_EVERY_COLUMN = [
    ("find_median_of", (), lambda f: f.median()),
    ("find_smallest_of", (), lambda f: f.min()),
    ("find_biggest_of", (), lambda f: f.max()),
    ("find_standard_deviation_of", (), lambda f: f.std()),
    ("find_percentile_of", (90,), lambda f: f.quantile(0.9)),
]


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, args, pandas_way", _EVERY_COLUMN)
def test_no_column_means_every_number_column_as_find_average_of(fast, word, args, pandas_way, capsys):
    table = _marks(fast)
    numbers = ["hours", "marks", "height"]
    frame = table.as_pandas()
    capsys.readouterr()
    got = getattr(table, word)(*args).as_pandas()
    said = capsys.readouterr().out
    assert "No column named, so every number column is used: hours, marks, height." in said
    assert list(got.columns) == numbers  # each column keeps its name, as find_average_of()
    want = pandas_way(frame[numbers])
    for name in numbers:
        assert got[name].iloc[0] == pytest.approx(want[name], rel=1e-12)
    grouped = getattr(table, word)(*args, for_each_group_in="class").as_pandas()
    shape = table.find_average_of(for_each_group_in="class").as_pandas()
    assert list(grouped.columns) == list(shape.columns) == ["class", *numbers]
    want = pandas_way(frame.groupby("class")[numbers]).reset_index()
    for name in numbers:
        assert grouped[name].tolist() == pytest.approx(want[name].tolist(), rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_percentile_with_no_column_takes_the_percent_by_name(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        by_name = table.find_percentile_of(percent=90).as_pandas()
        by_place = table.find_percentile_of(90).as_pandas()
    assert by_name.equals(by_place)


# ---------------------------------------------------------------- rank 7: find_summary_of puts the group first
# owner's decision 2026-12-02 (rank 7): the group column(s) first, then "column", then the measures, as every grouped
# result (find_average_of(for_each_group_in=), pandas groupby().agg().reset_index())
@pytest.mark.parametrize("fast", ENGINES)
def test_find_summary_of_puts_the_group_column_first(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        one = table.find_summary_of("marks", show=["average", "count"], for_each_group_in="class").as_pandas()
        two = table.find_summary_of(["marks", "hours"], show=["average"],
                                    for_each_group_in=["class", "subject"]).as_pandas()
        joined = table.find_summary_of("name", show=["joined text"], for_each_group_in="class").as_pandas()
    assert list(one.columns) == ["class", "column", "average", "count"]
    assert list(two.columns) == ["class", "subject", "column", "average"]
    assert list(joined.columns) == ["class", "column", "joined text"]
    want = _marks().as_pandas().groupby("class")["marks"].agg(["mean", "count"]).reset_index()
    assert one["class"].tolist() == want["class"].tolist()
    assert one["average"].tolist() == pytest.approx(want["mean"].tolist(), rel=1e-12)
    assert one["count"].tolist() == want["count"].tolist()


# ---------------------------------------------------------------- rank 26: interval= never renames the value column
# owner's decision 2026-12-02 (rank 26): "marks", "marks 95 % CI low", "marks 95 % CI high", the level following
# interval=, with and without for_each_group_in=
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("word, args, pandas_way", [
    ("find_average_of", (), lambda s: s.mean()),
    ("find_median_of", (), lambda s: s.median()),
    ("find_percentile_of", (90,), lambda s: s.quantile(0.9)),
])
def test_interval_keeps_the_plain_column_name(fast, word, args, pandas_way):
    table = _marks(fast)
    frame = table.as_pandas()
    with sdata.hide_answer_lines():
        grouped = getattr(table, word)("marks", *args, for_each_group_in="class", interval=95).as_pandas()
        whole = getattr(table, word)("marks", *args, interval=90).as_pandas()
    assert list(grouped.columns) == ["class", "marks", "marks 95 % CI low", "marks 95 % CI high", "count"]
    assert list(whole.columns) == ["marks", "marks 90 % CI low", "marks 90 % CI high", "count"]
    assert grouped["marks"].tolist() == pytest.approx(pandas_way(frame.groupby("class")["marks"]).tolist(), rel=1e-12)
    assert whole["marks"][0] == pytest.approx(pandas_way(frame["marks"]), rel=1e-12)


# ---------------------------------------------------------------- rank 34: count_different_values_in keeps the name
# owner's decision 2026-12-02 (rank 34): the count of each group is under the column's own name, as find_average_of
# keeps "marks" and pandas groupby()[column].nunique().reset_index()
@pytest.mark.parametrize("fast", ENGINES)
def test_count_different_values_in_keeps_the_column_name(fast, capsys):
    table = _marks(fast)
    capsys.readouterr()
    got = table.count_different_values_in("name", for_each_group_in="class").as_pandas()
    assert 'The new table\'s column "name" holds the number of different values in each group.' in capsys.readouterr().out
    want = _marks().as_pandas().groupby("class")["name"].nunique().reset_index()
    assert list(got.columns) == list(want.columns) == ["class", "name"]
    assert got["name"].tolist() == want["name"].tolist()
    with sdata.hide_answer_lines():
        chained = table.count_different_values_in("name", for_each_group_in="class").sort_by("name")
    assert chained.as_pandas()["name"].tolist() == sorted(want["name"].tolist())


# ---------------------------------------------------------------- rank 11: count_each gives the counts
# owner's decision 2026-12-02 (rank 11): "count should give count"; in_percent=True adds the percent (within each
# group with for_each_group_in=), interval= goes with in_percent=True
def _fruit(fast=False):
    with sdata.hide_answer_lines():
        return sdata.table(sdata.get_example("fruit").as_pandas(), fast=fast)


@pytest.mark.parametrize("fast", ENGINES)
def test_count_each_gives_the_counts_and_in_percent_adds_the_percent(fast):
    table = _fruit(fast)
    frame = table.as_pandas()
    with sdata.hide_answer_lines():
        counts = table.count_each("fruit").as_pandas()
        both = table.count_each("fruit", in_percent=True).as_pandas()
        pairs = table.count_each(["shop", "fruit"]).as_pandas()
    want = frame["fruit"].value_counts(dropna=False)
    assert list(counts.columns) == ["fruit", "count"]
    assert counts["fruit"].tolist() == want.index.tolist() and counts["count"].tolist() == want.tolist()
    assert list(both.columns) == ["fruit", "count", "percent"]
    assert both["percent"].tolist() == (want * 100 / len(frame)).round(1).tolist()
    assert list(pairs.columns) == ["shop", "fruit", "count"]


@pytest.mark.parametrize("fast", ENGINES)
def test_count_each_for_each_group_is_pandas_groupby_value_counts(fast):
    table = _fruit(fast)
    frame = table.as_pandas()
    with sdata.hide_answer_lines():
        counts = table.count_each("fruit", for_each_group_in="shop").as_pandas()
        shares = table.count_each("fruit", for_each_group_in="shop", in_percent=True).as_pandas()
    want = frame.groupby("shop", dropna=False)["fruit"].value_counts(dropna=False).reset_index()
    assert list(counts.columns) == ["shop", "fruit", "count"]
    assert counts["shop"].tolist() == want["shop"].tolist()
    assert counts["fruit"].tolist() == want["fruit"].tolist()
    assert counts["count"].tolist() == want["count"].tolist()
    share = frame.groupby("shop", dropna=False)["fruit"].value_counts(dropna=False, normalize=True).reset_index()
    assert list(shares.columns) == ["shop", "fruit", "count", "percent"]
    assert shares["percent"].tolist() == pytest.approx((share["proportion"] * 100).round(1).tolist())
    for _, part in shares.groupby("shop"):
        assert part["percent"].sum() == pytest.approx(100, abs=0.2)


def test_count_each_interval_needs_in_percent():
    with pytest.raises(sdata.SimplydataError) as stop:
        _fruit().count_each("fruit", interval=95)
    assert 'table.count_each("fruit", in_percent=True, interval=95)' in str(stop.value)


def test_count_each_answers_on_a_scale_give_counts_unless_in_percent():
    levels = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
    with sdata.hide_answer_lines():
        table = sdata.table(sdata.get_example("course_feedback").as_pandas())
        counts = table.count_each(columns=["teaching"], in_order=levels).as_pandas()
        both = table.count_each(columns=["teaching"], in_order=levels, in_percent=True).as_pandas()
    assert not [c for c in counts.columns if c.startswith("percent")]
    assert "percent in top two" in both.columns and "percent agree" in both.columns
    assert counts.columns.tolist() == [c for c in both.columns if not c.startswith("percent")]


# ---------------------------------------------------------------- rank 31: decimal weights everywhere
# owner's decision 2026-12-02 (rank 31): find_median_of / find_percentile_of take decimal weights without
# weight_kind=, as find_average_of; whole-number weights give exactly what they gave before (the rows repeated)
_WEIGHTED = {"length": [1.2, 2.1, 3.1, 5.0, 9.4, 2.2, 7.7], "n": [1, 3, 2, 1, 2, 1, 1],
             "w": [0.5, 1.2, 3.0, 1.0, 2.0, 1.0, 1.0], "site": list("aabbaab")}


@pytest.mark.parametrize("fast", ENGINES)
def test_decimal_weights_are_taken_by_median_and_percentile(fast, capsys):
    import numpy as np
    import pandas as pd

    frame = pd.DataFrame(_WEIGHTED)
    table = sdata.table(frame, fast=fast)
    x, w, n = frame["length"].to_numpy(), frame["w"].to_numpy(), frame["n"].to_numpy()
    want = float(np.percentile(x, 90, weights=w, method="inverted_cdf"))
    assert table.find_percentile_of("length", 90, weights="w") == pytest.approx(want, rel=1e-12)
    assert "one rule for every weight" in capsys.readouterr().out  # since the one-rule decision (was: a note)
    assert table.find_median_of("length", weights="w") == pytest.approx(
        float(np.percentile(x, 50, weights=w, method="inverted_cdf")), rel=1e-12)
    assert table.find_median_of("length", weights="w") == table.find_median_of("length", weights="w",
                                                                                 weight_kind="analytic")
    # whole numbers: the same rule since the owner's decision of 2026-12-02 (one weighted rule)
    assert table.find_percentile_of("length", 90, weights="n") == pytest.approx(
        float(np.percentile(x, 90, weights=n, method="inverted_cdf")), rel=1e-12)
    grouped = table.find_median_of("length", weights="w", for_each_group_in="site").as_pandas()
    for site, part in frame.groupby("site"):
        assert grouped.loc[grouped["site"] == site, "length"].item() == pytest.approx(
            float(np.percentile(part["length"], 50, weights=part["w"], method="inverted_cdf")), rel=1e-12)


# ---------------------------------------------------------------- rank 36: correlation for each group
# owner's decision 2026-12-02 (rank 36): one row per group, the group column first, then the columns of
# show="result table"; each group's numbers from SciPy as without groups; a group too small is left out with a note
@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("method", ["pearson", "spearman", "kendall"])
def test_correlation_for_each_group_is_scipy_on_each_group(fast, method, capsys):
    import pandas as pd
    from scipy import stats

    maths = _marks().as_pandas()
    maths = maths[maths["subject"] == "Maths"]
    tiny = pd.DataFrame({"class": ["D", "D"], "hours": [1.0, 2.0], "marks": [3.0, 5.0]})
    frame = pd.concat([maths[["class", "hours", "marks"]], tiny], ignore_index=True)
    table = sdata.table(frame, fast=fast)
    capsys.readouterr()
    got = table.find_correlation_between("hours", "marks", test_method=method, for_each_group_in="class").as_pandas()
    said = capsys.readouterr().out
    one = sdata.table(maths[["class", "hours", "marks"]], fast=fast)
    with sdata.hide_answer_lines():
        plain = one.find_correlation_between("hours", "marks", test_method=method, show="result table").as_pandas()
    assert list(got.columns) == ["class", *plain.columns]
    assert got["class"].tolist() == ["A", "B", "C"]
    assert 'group "D" was left out' in said
    call = {"pearson": stats.pearsonr, "spearman": stats.spearmanr, "kendall": stats.kendalltau}[method]
    for _, row in got.iterrows():
        part = maths[maths["class"] == row["class"]]
        found = call(part["hours"], part["marks"])
        assert row["r"] == pytest.approx(found.statistic, rel=1e-9)
        with sdata.hide_answer_lines():  # the p-value as without groups (Spearman's from R cor.test() when R is on)
            alone = sdata.table(part[["hours", "marks"]], fast=fast).find_correlation_between(
                "hours", "marks", test_method=method, show="result table").as_pandas()
        assert row["p-value"] == pytest.approx(alone["p-value"][0], rel=1e-12)
        if method != "spearman":
            assert row["p-value"] == pytest.approx(found.pvalue, rel=1e-6)
        assert row["rows"] == len(part)


# ---------------------------------------------------------------- rank 15: a list of columns, one row per column
# owner's decision 2026-12-02 (rank 15): a "column" column first (after the groups), the measures named as in the
# one-column result or find_summary_of; each row as the one-column call gives it
@pytest.mark.parametrize("fast", ENGINES)
def test_most_common_of_a_list_gives_one_row_per_column(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.find_most_common_of(["marks", "hours"]).as_pandas()
        grouped = table.find_most_common_of(["marks", "hours"], for_each_group_in="class").as_pandas()
        alone = {c: table.find_most_common_of(c) for c in ("marks", "hours")}
        alone_grouped = {c: table.find_most_common_of(c, for_each_group_in="class").as_pandas()
                         for c in ("marks", "hours")}
    assert list(got.columns) == ["column", "most common", "count", "percent", "values with that count"]
    assert got["column"].tolist() == ["marks", "hours"]
    assert got["most common"].tolist() == [alone["marks"], alone["hours"]]
    assert list(grouped.columns) == ["class", "column", "most common", "count", "percent", "values with that count"]
    for c in ("marks", "hours"):
        part = grouped[grouped["column"] == c].reset_index(drop=True)
        one = alone_grouped[c]
        assert part["class"].tolist() == one["class"].tolist()
        assert part["most common"].tolist() == one[f"most common {c}"].tolist()
        assert part["count"].tolist() == one["count"].tolist()
        assert part["percent"].tolist() == pytest.approx(one["percent"].tolist())


@pytest.mark.parametrize("fast", ENGINES)
def test_percent_of_rows_where_a_list_gives_one_row_per_column(fast):
    table = _marks(fast)
    with sdata.hide_answer_lines():
        got = table.find_percent_of_rows_where(["marks", "hours"], is_above=5).as_pandas()
        grouped = table.find_percent_of_rows_where(["marks", "hours"], is_above=5, for_each_group_in="class").as_pandas()
        alone = {c: table.find_percent_of_rows_where(c, is_above=5, for_each_group_in="class").as_pandas()
                 for c in ("marks", "hours")}
        whole = {c: table.find_percent_of_rows_where(c, is_above=5) for c in ("marks", "hours")}
    assert list(got.columns) == ["column", "matching rows", "rows", "percent", "percent 95 % CI low",
                                 "percent 95 % CI high"]
    assert got["percent"].tolist() == pytest.approx([whole["marks"], whole["hours"]], rel=1e-12)
    assert list(grouped.columns) == ["class", "column", *alone["marks"].columns[1:]]
    for c in ("marks", "hours"):
        part = grouped[grouped["column"] == c].drop(columns="column").reset_index(drop=True)
        assert part.equals(alone[c]) or part.astype(object).equals(alone[c].astype(object))


def test_most_common_of_a_list_of_mixed_kinds_stops_kindly():
    with pytest.raises(sdata.SimplydataError, match="of one kind"):
        _marks().find_most_common_of(["marks", "class"])


# ---------------------------------------------------------------- rank 16: a list to a one-column compare_ word
# owner's decision 2026-12-02 (rank 16): stop kindly with one call per column, ready to copy (compare_spreads_of with
# a list runs Box's M since the re-asked decision of the same day; its test is below). compare_shape_to with a list
# and "normal" runs a test of the columns together (book gaps, batch D, F21: tests/test_book_gaps_d.py); with any
# other shape it still stops with one call per column, which this test checks with "gamma".
@pytest.mark.parametrize("word, args, groups", [
    ("compare_each_pair_of", (["marks", "hours"],), "class"),
    ("compare_counts_of", (["subject", "class"],), "name"),
    ("compare_shape_to", (["marks", "hours"], "gamma"), None),
])
def test_a_list_to_a_one_column_compare_word_shows_one_call_per_column(word, args, groups):
    options = {"for_each_group_in": groups} if groups else {}
    with pytest.raises(sdata.SimplydataError) as stop:
        getattr(_marks(), word)(*args, **options)
    said = str(stop.value)
    assert f"{word}() compares one column at a time" in said
    rest = (', "gamma"' if word == "compare_shape_to" else "") + (f', for_each_group_in="{groups}"' if groups else "")
    for column in args[0]:
        assert f'table.{word}("{column}"{rest})' in said


# ---------------------------------------------------------------- rank 19: interval= sets the level of the intervals
# owner's decision 2026-12-02 (rank 19): interval= (as on compare_risks) where the parent call takes the level; the
# interval always comes from the parent at that level, never rescaled; paths without one stop kindly
def _two_classes(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
    frame = frame[(frame["subject"] == "Maths") & (frame["class"] != "C")].reset_index(drop=True)
    groups = [frame.loc[frame["class"] == c, "marks"].to_numpy(float) for c in ("A", "B")]
    return sdata.table(frame, fast=fast), groups


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("test_method, trim", [("welch", 0), ("student", 0), ("yuen", 0.2)])
@pytest.mark.parametrize("sides, alternative", [({}, "two-sided"), ({"sides": 1, "higher": "A"}, "greater")])
def test_compare_averages_of_interval_is_scipy_at_that_level(fast, test_method, trim, sides, alternative):
    from scipy import stats

    table, (a, b) = _two_classes(fast)
    with sdata.hide_answer_lines():
        got = table.compare_averages_of("marks", for_each_group_in="class", test_method=test_method, interval=90,
                                        **sides).as_pandas()
    want = stats.ttest_ind(a, b, equal_var=test_method == "student", trim=trim,
                           alternative=alternative).confidence_interval(confidence_level=0.90)
    assert "difference 95 % CI low" not in got.columns
    assert got["difference 90 % CI low"][0] == pytest.approx(want.low, rel=1e-12)
    assert got["difference 90 % CI high"][0] == pytest.approx(want.high, rel=1e-12)


def test_compare_averages_of_interval_says_the_level_and_refuses_a_share(capsys):
    table, _ = _two_classes()
    table.compare_averages_of("marks", for_each_group_in="class", interval=90)
    assert "(90 % CI of the difference" in capsys.readouterr().out
    with pytest.raises(sdata.SimplydataError, match="such as interval=95"):
        table.compare_averages_of("marks", for_each_group_in="class", interval=0.95)


@pytest.mark.parametrize("options, said", [
    ({"test_method": "brunner-munzel"}, "SciPy brunnermunzel"),
    ({"test_method": "median"}, "SciPy median_test"),
    ({"same_within": 5}, "90 % for two one-sided tests"),
    ({"test_method": "jonckheere", "in_order": ["A", "B"]}, "jonckheere_terpstra"),
])
def test_compare_averages_of_interval_stops_kindly_where_the_parent_has_no_level(options, said):
    table, _ = _two_classes()
    with pytest.raises(sdata.SimplydataError, match="interval=90 cannot be used here") as stop:
        table.compare_averages_of("marks", for_each_group_in="class", interval=90, **options)
    assert said in str(stop.value)


def test_compare_averages_of_interval_r_parts_at_that_level(needs_r_4_6):
    import numpy as np

    from simplydata._r import r_call

    table, (a, b) = _two_classes()
    with sdata.hide_answer_lines():
        welch = table.compare_averages_of("marks", for_each_group_in="class", interval=90).as_pandas()
        ranks = table.compare_averages_of("marks", for_each_group_in="class", based_on="ranks",
                                          interval=90).as_pandas()
    g = r_call("as.numeric(effectsize::hedges_g(a, b, ci = 0.9)[c('CI_low', 'CI_high')])", packages=("effectsize",),
               a=a, b=b)
    assert [welch["effect size 90 % CI low"][0], welch["effect size 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(g, dtype=float)), rel=1e-9)
    shift = r_call("as.numeric(stats::wilcox.test(a, b, conf.int = TRUE, conf.level = 0.9, exact = TRUE, "
                   "correct = TRUE)$conf.int)", packages=(), a=a, b=b)
    assert [ranks["shift 90 % CI low"][0], ranks["shift 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(shift, dtype=float)), rel=1e-9)


def _maths(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
    frame = frame[frame["subject"] == "Maths"].reset_index(drop=True)
    return sdata.table(frame, fast=fast), frame["marks"].to_numpy(float)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("sides, alternative", [({}, "two-sided"), ({"sides": 1, "lower": "average"}, "less")])
def test_compare_average_to_interval_is_scipy_at_that_level(fast, sides, alternative, capsys):
    from scipy import stats

    table, values = _maths(fast)
    got = table.compare_average_to("marks", 60, interval=90, **sides).as_pandas()
    want = stats.ttest_1samp(values, 60, alternative=alternative).confidence_interval(confidence_level=0.90)
    assert "average 95 % CI low" not in got.columns
    assert got["average 90 % CI low"][0] == pytest.approx(want.low, rel=1e-12)
    assert got["average 90 % CI high"][0] == pytest.approx(want.high, rel=1e-12)
    assert "90 % CI of the average" in capsys.readouterr().out


def test_compare_average_to_interval_stops_kindly():
    table, _ = _maths()
    with pytest.raises(sdata.SimplydataError, match="such as interval=95"):
        table.compare_average_to("marks", 60, interval=0.9)
    with pytest.raises(sdata.SimplydataError, match="interval=90 cannot be used here: same_within="):
        table.compare_average_to("marks", 60, same_within=5, interval=90)
    with pytest.raises(sdata.SimplydataError, match="interval= cannot be used with test_method=\"bayesian\""):
        table.compare_average_to("marks", 60, test_method="bayesian", interval=90)


def test_compare_average_to_interval_r_parts_at_that_level(needs_r):
    import numpy as np

    from simplydata._r import r_call

    table, values = _maths()
    with sdata.hide_answer_lines():
        got = table.compare_average_to("marks", 60, interval=90).as_pandas()
        z = table.compare_average_to("marks", 60, test_method="z", standard_deviation=10, interval=90).as_pandas()
    d = r_call("as.numeric(effectsize::cohens_d(x, mu = 60, ci = 0.9)[c('CI_low', 'CI_high')])",
               packages=("effectsize",), x=values)
    assert [got["effect size 90 % CI low"][0], got["effect size 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(d, dtype=float)), rel=1e-9)
    want = r_call("as.numeric(BSDA::z.test(x, mu = 60, sigma.x = 10, conf.level = 0.9)$conf.int)",
                  packages=("BSDA",), x=values)
    assert [z["average 90 % CI low"][0], z["average 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(want, dtype=float)), rel=1e-9)


def _wide_marks(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
    wide = frame.pivot_table(index="name", columns="subject", values="marks").reset_index()
    return sdata.table(wide, fast=fast), wide["Maths"].to_numpy(float), wide["Science"].to_numpy(float)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("sides, alternative", [({}, "two-sided"), ({"sides": 1, "higher": "after"}, "greater")])
def test_compare_before_and_after_interval_is_scipy_at_that_level(fast, sides, alternative, capsys):
    from scipy import stats

    table, before, after = _wide_marks(fast)
    got = table.compare_before_and_after("Maths", "Science", interval=90, **sides).as_pandas()
    want = stats.ttest_rel(after, before, alternative=alternative).confidence_interval(confidence_level=0.90)
    assert "average change 95 % CI low" not in got.columns
    assert got["average change 90 % CI low"][0] == pytest.approx(want.low, rel=1e-12)
    assert got["average change 90 % CI high"][0] == pytest.approx(want.high, rel=1e-12)
    assert "90 % CI of the average change" in capsys.readouterr().out


@pytest.mark.parametrize("options, said", [
    ({"test_method": "sign"}, "statsmodels sign_test"),
    ({"same_within": 5}, "90 % for two one-sided tests"),
])
def test_compare_before_and_after_interval_stops_kindly(options, said):
    table, _, _ = _wide_marks()
    with pytest.raises(sdata.SimplydataError, match="interval=90 cannot be used here") as stop:
        table.compare_before_and_after("Maths", "Science", interval=90, **options)
    assert said in str(stop.value)


def test_compare_before_and_after_interval_stops_kindly_for_bowker():
    table = sdata.table({"before": ["mild", "moderate", "severe", "mild", "moderate", "severe", "mild", "severe"],
                         "after": ["moderate", "severe", "mild", "severe", "mild", "moderate", "mild", "mild"]})
    with pytest.raises(sdata.SimplydataError, match="Bowker's test of symmetry"):
        table.compare_before_and_after("before", "after", interval=90)


def test_compare_before_and_after_interval_r_parts_at_that_level(needs_r):
    import numpy as np

    from simplydata._r import r_call

    table, before, after = _wide_marks()
    with sdata.hide_answer_lines():
        got = table.compare_before_and_after("Maths", "Science", interval=90).as_pandas()
    d = r_call("as.numeric(effectsize::cohens_d(x, mu = 0, ci = 0.9)[c('CI_low', 'CI_high')])",
               packages=("effectsize",), x=after - before)
    assert [got["effect size 90 % CI low"][0], got["effect size 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(d, dtype=float)), rel=1e-9)
    yes_no = sdata.table({"before": ["yes"] * 6 + ["no"] * 10, "after": ["yes", "no", "no", "no", "yes", "no"]
                          + ["yes"] * 6 + ["no"] * 4})
    with sdata.hide_answer_lines():
        mc = yes_no.compare_before_and_after("before", "after", interval=90).as_pandas()
    ci = r_call("as.numeric(exact2x2::mcnemarExactDP(x = 6, m = 10, n = 16, conf.level = 0.9)$conf.int)",
                packages=("exact2x2",))
    assert [mc["effect size 90 % CI low"][0], mc["effect size 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(ci, dtype=float) * 100), rel=1e-9)


def _maths_pairs(fast=False):
    table, _ = _maths(fast)
    frame = table.as_pandas()
    return table, frame["hours"].to_numpy(float), frame["marks"].to_numpy(float)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("sides, alternative", [({}, "two-sided"), ({"sides": 1, "higher": "positive"}, "greater")])
def test_find_correlation_between_interval_is_scipy_at_that_level(fast, sides, alternative, capsys):
    from scipy import stats

    table, hours, marks = _maths_pairs(fast)
    got = table.find_correlation_between("hours", "marks", show="result table", interval=90, **sides).as_pandas()
    want = stats.pearsonr(hours, marks, alternative=alternative).confidence_interval(confidence_level=0.90)
    assert "95 % CI low" not in got.columns
    assert got["90 % CI low"][0] == pytest.approx(want.low, rel=1e-12)
    assert got["90 % CI high"][0] == pytest.approx(want.high, rel=1e-12)
    assert "90 % CI)" in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
def test_find_correlation_between_interval_and_interval_by_work_together(fast):
    import numpy as np
    from scipy import stats

    table, hours, marks = _maths_pairs(fast)
    with sdata.hide_answer_lines():
        got = table.find_correlation_between("hours", "marks", show="result table", interval=90,
                                             interval_by="bootstrap", resamples=999).as_pandas()
    want = stats.bootstrap((hours, marks), lambda x, y, axis=-1: stats.pearsonr(x, y, axis=axis).statistic,
                           n_resamples=999, confidence_level=0.90, method="BCa", paired=True, vectorized=True,
                           rng=np.random.default_rng(1)).confidence_interval
    assert got["interval from"][0] == "bootstrap (BCa)"
    assert got["90 % CI low"][0] == pytest.approx(want.low, rel=1e-9)
    assert got["90 % CI high"][0] == pytest.approx(want.high, rel=1e-9)


@pytest.mark.parametrize("fast", ENGINES)
def test_find_correlation_between_interval_for_each_group(fast):
    from scipy import stats

    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
        got = sdata.table(frame, fast=fast).find_correlation_between("hours", "marks", for_each_group_in="class",
                                                                     interval=90).as_pandas()
    for _, row in got.iterrows():
        part = frame[frame["class"] == row["class"]]
        want = stats.pearsonr(part["hours"], part["marks"]).confidence_interval(confidence_level=0.90)
        assert [row["90 % CI low"], row["90 % CI high"]] == pytest.approx([want.low, want.high], rel=1e-12)


@pytest.mark.parametrize("columns, options, said", [
    (("hours", "marks", "height"), {}, "three or more columns"),
    (("hours", "marks"), {"allowing_for": "height"}, "ppcor"),
    (("hours", "marks"), {"show": "covariance"}, "DataFrame.cov()"),
    (("hours", "marks"), {"test_method": "chatterjee xi"}, "chatterjee xi"),
    (("hours", "marks"), {"test_method": "spearman", "sides": 1, "higher": "positive"}, "two-sided only"),
])
def test_find_correlation_between_interval_stops_kindly(columns, options, said):
    table = _marks()
    with pytest.raises(sdata.SimplydataError, match="interval=90 cannot be used here") as stop:
        table.find_correlation_between(*columns, interval=90, **options)
    assert said in str(stop.value)
    with pytest.raises(sdata.SimplydataError, match="such as interval=95"):
        table.find_correlation_between("hours", "marks", interval=0.95)


def test_find_correlation_between_interval_r_parts_at_that_level(needs_r):
    import numpy as np

    from simplydata._r import r_call

    table, hours, marks = _maths_pairs()
    with sdata.hide_answer_lines():
        got = table.find_correlation_between("hours", "marks", test_method="kendall", show="result table",
                                             interval=90).as_pandas()
    want = np.asarray(r_call("as.numeric(DescTools::KendallTauB(x, y, conf.level = 0.9))", packages=("DescTools",),
                             x=hours, y=marks), dtype=float)
    assert [got["90 % CI low"][0], got["90 % CI high"][0]] == pytest.approx(list(want[1:3]), rel=1e-9)


def _maths_groups(fast=False):
    table, _ = _maths(fast)
    frame = table.as_pandas()
    return table, {c: frame.loc[frame["class"] == c, "marks"].to_numpy(float) for c in ("A", "B", "C")}


@pytest.mark.parametrize("fast", ENGINES)
def test_compare_each_pair_of_interval_is_scipy_at_that_level(fast, capsys):
    from scipy import stats

    table, groups = _maths_groups(fast)
    welch = table.compare_each_pair_of("marks", for_each_group_in="class", interval=90).as_pandas()
    tukey = table.compare_each_pair_of("marks", for_each_group_in="class", test_method="tukey",
                                       interval=90).as_pandas()
    assert "difference 95 % CI low" not in welch.columns and "difference 95 % CI low" not in tukey.columns
    hsd = stats.tukey_hsd(*groups.values()).confidence_interval(confidence_level=0.90)
    index = {"A": 0, "B": 1, "C": 2}
    for w, t in zip(welch.itertuples(index=False), tukey.to_dict("records")):
        g1, g2 = w[0], w[1]
        want = stats.ttest_ind(groups[g1], groups[g2], equal_var=False).confidence_interval(confidence_level=0.90)
        assert [welch.loc[(welch["group 1"] == g1) & (welch["group 2"] == g2), c].iloc[0]
                for c in ("difference 90 % CI low", "difference 90 % CI high")] == pytest.approx(
            [want.low, want.high], rel=1e-12)
        i, j = index[t["group 1"]], index[t["group 2"]]
        assert [t["difference 90 % CI low"], t["difference 90 % CI high"]] == pytest.approx(
            [hsd.low[i, j], hsd.high[i, j]], rel=1e-12)
    assert "(90 % CI " in capsys.readouterr().out


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("side, alternative", [({"lower": "A"}, "greater"), ({"higher": "A"}, "less")])
def test_compare_each_pair_of_dunnett_one_sided_is_scipy(fast, side, alternative):
    import numpy as np
    from scipy import stats

    table, groups = _maths_groups(fast)
    with sdata.hide_answer_lines():
        got = table.compare_each_pair_of("marks", for_each_group_in="class", against="A", sides=1, interval=90,
                                         **side).as_pandas()
    want = stats.dunnett(groups["B"], groups["C"], control=groups["A"], alternative=alternative,
                         rng=np.random.default_rng(1))
    ci = want.confidence_interval(confidence_level=0.90)
    assert got["p-value (adjusted)"].tolist() == pytest.approx(list(want.pvalue), rel=1e-12)
    assert got["difference 90 % CI low"].tolist() == pytest.approx(list(ci.low), rel=1e-12)
    assert got["difference 90 % CI high"].tolist() == pytest.approx(list(ci.high), rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_compare_each_pair_of_two_groups_one_sided_is_scipy(fast):
    from scipy import stats

    table, (a, b) = _two_classes(fast)
    with sdata.hide_answer_lines():
        got = table.compare_each_pair_of("marks", for_each_group_in="class", sides=1, higher="B").as_pandas()
    want = stats.ttest_ind(a, b, equal_var=False, alternative="less")
    assert got["p-value"][0] == pytest.approx(want.pvalue, rel=1e-12)
    assert got["p-value (Holm)"][0] == pytest.approx(want.pvalue, rel=1e-12)
    assert got["difference 95 % CI low"][0] == float("-inf")
    assert got["difference 95 % CI high"][0] == pytest.approx(want.confidence_interval(0.95).high, rel=1e-12)
    assert got["sides"][0] == "one-sided: B higher"
    x, y = [3.1, 4.7, 2.2, 5.9, 4.1], [6.3, 5.2, 7.8, 4.4, 6.9]  # no ties: SciPy's exact p-value is R's
    with sdata.hide_answer_lines():
        ranks = sdata.table({"g": ["A"] * 5 + ["B"] * 5, "y": x + y}, fast=fast).compare_each_pair_of(
            "y", for_each_group_in="g", based_on="ranks", sides=1, higher="B").as_pandas()
    assert ranks["sides"][0] == "one-sided: B higher"
    assert ranks["p-value"][0] == pytest.approx(stats.mannwhitneyu(x, y, alternative="less", method="exact").pvalue,
                                                rel=1e-12)


@pytest.mark.parametrize("fast", ENGINES)
def test_compare_each_pair_of_percents_and_matched_interval(fast):
    from statsmodels.stats.proportion import confint_proportions_2indep
    from scipy import stats

    farms = sdata.table({"farm": ["a"] * 10 + ["b"] * 10, "resistant": ["yes"] * 3 + ["no"] * 7 + ["yes"] * 7
                         + ["no"] * 3}, fast=fast)
    with sdata.hide_answer_lines():
        got = farms.compare_each_pair_of("resistant", for_each_group_in="farm", based_on="percents", value="yes",
                                         interval=90).as_pandas()
    want = confint_proportions_2indep(3, 10, 7, 10, method="newcomb", compare="diff", alpha=0.10)
    assert [got["difference 90 % CI low"][0], got["difference 90 % CI high"][0]] == pytest.approx(list(want), rel=1e-12)
    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
        paired = sdata.table(frame, fast=fast).compare_each_pair_of("marks", for_each_group_in="subject",
                                                                    matched_by="name", interval=90).as_pandas()
    wide = frame.pivot_table(index="name", columns="subject", values="marks")
    row = paired.iloc[0]
    want = stats.ttest_rel(wide[row["group 1"]], wide[row["group 2"]]).confidence_interval(confidence_level=0.90)
    assert [row["difference 90 % CI low"], row["difference 90 % CI high"]] == pytest.approx([want.low, want.high],
                                                                                            rel=1e-12)


@pytest.mark.parametrize("options, said", [
    ({"test_method": "tukey", "sides": 1, "lower": "A"}, "SciPy tukey_hsd"),
    ({"sides": 1, "higher": "B"}, "with 3 groups"),
    ({"test_method": "dunn", "interval": 90}, "Dunn's test"),
    ({"show": "letters", "interval": 90}, 'show="letters"'),
    ({"matched_by": "name", "for_each_group_in": "subject", "sides": 1, "higher": "Maths"},
     "compare_before_and_after"),
    ({"test_method": "games-howell", "sides": 1, "lower": "A"}, "against="),
])
def test_compare_each_pair_of_interval_and_sides_stop_kindly(options, said):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("marks").as_pandas()
    table = sdata.table(frame if "matched_by" in options else frame[frame["subject"] == "Maths"])
    options = {"for_each_group_in": "class", **options}
    with pytest.raises(sdata.SimplydataError, match="cannot be used here") as stop:
        table.compare_each_pair_of("marks", **options)
    assert said in str(stop.value)


def test_compare_each_pair_of_interval_r_parts_at_that_level(needs_r):
    import numpy as np
    import pandas as pd

    from simplydata._r import r_call

    table, groups = _maths_groups()
    with sdata.hide_answer_lines():
        got = table.compare_each_pair_of("marks", for_each_group_in="class", test_method="games-howell",
                                         interval=90).as_pandas()
    y = np.concatenate(list(groups.values()))
    g = np.repeat(np.array(list(groups), dtype=object), [len(v) for v in groups.values()])
    want = r_call("r <- rstatix::games_howell_test(data.frame(y = y, g = factor(g)), y ~ g, conf.level = 0.9); "
                  "list(low = -r$conf.high, high = -r$conf.low)", packages=("rstatix",), y=y, g=g)
    assert got["difference 90 % CI low"].tolist() == pytest.approx(list(np.asarray(want["low"], dtype=float)), rel=1e-9)
    assert got["difference 90 % CI high"].tolist() == pytest.approx(list(np.asarray(want["high"], dtype=float)),
                                                                    rel=1e-9)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("test_method, scipy_name", [("ansari", "ansari"), ("mood", "mood")])
@pytest.mark.parametrize("side, alternative", [({"higher": "A"}, "greater"), ({"lower": "A"}, "less")])
def test_compare_spreads_of_one_sided_is_scipy(fast, test_method, scipy_name, side, alternative):
    from scipy import stats

    table, (a, b) = _two_classes(fast)
    with sdata.hide_answer_lines():
        got = table.compare_spreads_of("marks", for_each_group_in="class", test_method=test_method, sides=1,
                                       **side).as_pandas()
    want = getattr(stats, scipy_name)(a, b, alternative=alternative)
    assert got["p-value"][0] == pytest.approx(want.pvalue, rel=1e-12)
    assert got["statistic"][0] == pytest.approx(want.statistic, rel=1e-12)
    assert got["sides"][0] == f"one-sided: {'A' if alternative == 'greater' else 'B'} more spread out"


@pytest.mark.parametrize("options, said", [
    ({"interval": 90}, "Levene's test (SciPy levene) gives a p-value, not an interval"),
    ({"test_method": "fligner", "interval": 90}, 'test_method="f"'),
    ({"sides": 1, "higher": "A"}, 'test_method="f", "ansari" or "mood"'),
    ({"test_method": "bartlett", "sides": 1, "higher": "A"}, "SciPy bartlett"),
])
def test_compare_spreads_of_interval_and_sides_stop_kindly(options, said):
    table, _ = _two_classes()
    with pytest.raises(sdata.SimplydataError, match="cannot be used here") as stop:
        table.compare_spreads_of("marks", for_each_group_in="class", **options)
    assert said in str(stop.value)


def test_compare_spreads_of_f_test_level_and_side_are_r_var_test(needs_r):
    import numpy as np

    from simplydata._r import r_call

    table, (a, b) = _two_classes()
    with sdata.hide_answer_lines():
        got = table.compare_spreads_of("marks", for_each_group_in="class", test_method="f", interval=90, sides=1,
                                       lower="A").as_pandas()
    want = r_call("t <- stats::var.test(a, b, alternative = 'less', conf.level = 0.9); list(p = t$p.value, "
                  "ci = as.numeric(t$conf.int))", packages=(), a=a, b=b)
    assert got["p-value"][0] == pytest.approx(float(np.asarray(want["p"])[0]), rel=1e-9)
    assert [got["ratio 90 % CI low"][0], got["ratio 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(want["ci"], dtype=float)), rel=1e-9)


def _farms(fast=False):
    return sdata.table({"farm": ["a"] * 10 + ["b"] * 10,
                        "resistant": ["yes"] * 2 + ["no"] * 8 + ["yes"] * 7 + ["no"] * 3}, fast=fast)


@pytest.mark.parametrize("fast", ENGINES)
@pytest.mark.parametrize("side, alternative", [({"higher": "b"}, "less"), ({"lower": "b"}, "greater"),
                                               ({"higher": "a"}, "greater")])
def test_compare_counts_of_fisher_one_sided_is_scipy(fast, side, alternative):
    from scipy import stats

    with sdata.hide_answer_lines():
        got = _farms(fast).compare_counts_of("resistant", for_each_group_in="farm", test_method="fisher", sides=1,
                                             **side).as_pandas()
    want = stats.fisher_exact([[2, 7], [8, 3]], alternative=alternative)  # rows yes, no; columns a, b
    assert got["p-value"][0] == pytest.approx(want.pvalue, rel=1e-12)
    assert got["statistic"][0] == pytest.approx(want.statistic, rel=1e-12)
    assert got["sides"][0] == f"one-sided: {'b' if alternative == 'less' else 'a'} higher"


@pytest.mark.parametrize("fast", ENGINES)
def test_compare_counts_of_interval_names_the_level(fast):
    with sdata.hide_answer_lines():
        got = _farms(fast).compare_counts_of("resistant", for_each_group_in="farm", interval=90).as_pandas()
    assert "effect size 90 % CI low" in got.columns and "effect size 95 % CI low" not in got.columns


@pytest.mark.parametrize("options, said", [
    ({"sides": 1, "higher": "b"}, 'test_method="fisher", sides=1, higher="b"'),
    ({"test_method": "g", "sides": 1, "higher": "b"}, 'test_method="g" looks for a difference either way'),
    ({"test_method": "trend", "in_order": ["a", "b"], "interval": 90}, "prop.trend.test"),
    ({"show": "cells", "interval": 90}, "standardised residual"),
])
def test_compare_counts_of_interval_and_sides_stop_kindly(options, said):
    with pytest.raises(sdata.SimplydataError, match="cannot be used here") as stop:
        _farms().compare_counts_of("resistant", for_each_group_in="farm", **options)
    assert said in str(stop.value)


def test_compare_counts_of_interval_is_r_effectsize_at_that_level(needs_r):
    import numpy as np

    from simplydata._r import r_call

    with sdata.hide_answer_lines():
        got = _farms().compare_counts_of("resistant", for_each_group_in="farm", interval=90).as_pandas()
    want = r_call("as.numeric(effectsize::cramers_v(x, adjust = FALSE, ci = 0.9, alternative = 'two.sided')"
                  "[c('CI_low', 'CI_high')])", packages=("effectsize",),
                  x=np.array([[8.0, 3.0], [2.0, 7.0]]))  # rows no, yes; columns a, b (sorted, as compare_counts_of)
    assert [got["effect size 90 % CI low"][0], got["effect size 90 % CI high"][0]] == pytest.approx(
        list(np.asarray(want, dtype=float)), rel=1e-9)


def _school(fast=False):
    with sdata.hide_answer_lines():
        frame = sdata.get_example("school").as_pandas()
    return sdata.table(frame, fast=fast), frame


@pytest.mark.parametrize("fast", ENGINES)
def test_explain_interval_is_statsmodels_conf_int_at_that_level(fast):
    import numpy as np
    import statsmodels.api as sm

    table, frame = _school(fast)
    with sdata.hide_answer_lines():
        lm = table.explain("marks", using=["hours", "sleep"], interval=90).as_pandas()
        logit = table.explain("passed", using=["hours"], outcome="yes or no", interval=90).as_pandas()
    used = frame.dropna(subset=["marks", "hours", "sleep"])
    X = sm.add_constant(used[["hours", "sleep"]].astype(float))
    want = sm.OLS(used["marks"].astype(float), X).fit().conf_int(alpha=0.10).to_numpy()
    assert "95 % CI low" not in lm.columns
    assert np.allclose(lm[["90 % CI low", "90 % CI high"]].to_numpy(dtype=float)[:3], want, rtol=1e-10)
    used = frame.dropna(subset=["passed", "hours"])
    yes = (used["passed"].astype(str).str.lower().isin(["yes", "true", "1"])).astype(float)
    fit = sm.GLM(yes, sm.add_constant(used[["hours"]].astype(float)), family=sm.families.Binomial()).fit()
    ends = np.exp(fit.conf_int(alpha=0.10).to_numpy())
    assert np.allclose(logit[["90 % CI low", "90 % CI high"]].to_numpy(dtype=float)[:2], ends, rtol=1e-6)


def test_explain_interval_says_the_level(capsys):
    table, _ = _school()
    table.explain("marks", using=["hours"], interval=90)
    assert "(90 % CI " in capsys.readouterr().out
    with pytest.raises(sdata.SimplydataError, match="such as interval=95"):
        table.explain("marks", using=["hours"], interval=0.9)


@pytest.mark.parametrize("options, said", [
    ({"interval": 90, "for_percentile": 50}, "for_percentile="),
    ({"interval": 90, "curve_for": "hours"}, "curve_for="),
    ({"sides": 1, "higher": "hours"}, "look either way"),
])
def test_explain_interval_and_sides_stop_kindly(options, said):
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="cannot be used here") as stop:
        table.explain("marks", using=["hours"], **options)
    assert said in str(stop.value)


def test_explain_profile_interval_is_r_confint_at_that_level(needs_r):
    import numpy as np

    from simplydata._r import r_call

    table, frame = _school()
    with sdata.hide_answer_lines():
        got = table.explain("days_absent", using=["hours"], outcome="counts", interval_by="profile",
                            interval=90).as_pandas()
    want = r_call("m <- stats::glm(y ~ x, family = stats::poisson); unname(as.matrix(suppressMessages("
                  "stats::confint(m, level = 0.9))))", packages=(), y=frame["days_absent"].to_numpy(float),
                  x=frame["hours"].to_numpy(float))
    assert np.allclose(got[["90 % CI low", "90 % CI high"]].to_numpy(dtype=float)[:2],
                       np.exp(np.asarray(want, dtype=float)), rtol=1e-6)


# ---------------------------------------------------------------- rank 16 re-asked: Box's M
# owner's decision 2026-12-02 (rank 16, re-asked): compare_spreads_of with a list runs statsmodels test_cov_oneway
@pytest.mark.parametrize("fast", ENGINES)
def test_compare_spreads_of_a_list_runs_box_m_from_statsmodels(fast, capsys):
    import numpy as np
    from statsmodels.stats.multivariate import test_cov_oneway

    table, frame = _school(fast)
    got = table.compare_spreads_of(["marks", "sleep"], for_each_group_in="breakfast").as_pandas()
    said = capsys.readouterr().out
    used = frame.dropna(subset=["marks", "sleep", "breakfast"])
    parts = [used.loc[used["breakfast"] == g, ["marks", "sleep"]].to_numpy(float) for g in sorted(used["breakfast"].unique())]
    want = test_cov_oneway([np.cov(p, rowvar=False, ddof=1) for p in parts], [len(p) for p in parts])
    assert list(got.columns) == ["term", "statistic name", "statistic", "degrees of freedom 1", "degrees of freedom 2",
                                 "p-value"]
    assert got["statistic name"].tolist() == ["chi-square", "F"]  # not statsmodels "chi2"
    assert got["statistic"].tolist() == pytest.approx([want.statistic_chi2, want.statistic_f], rel=1e-12)
    assert got["p-value"].tolist() == pytest.approx([want.pvalue_chi2, want.pvalue_f], rel=1e-12)
    assert got["degrees of freedom 1"].tolist() == pytest.approx([want.df_chi2, want.df_f[0]], rel=1e-12)
    assert got["degrees of freedom 2"][1] == pytest.approx(want.df_f[1], rel=1e-12)
    assert f"{len(frame) - len(used)} rows" in said and "very sensitive to data that are not normal" in said


def test_compare_spreads_of_a_list_refuses_the_one_column_options():
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError, match="runs Box's M"):
        table.compare_spreads_of(["marks", "sleep"], for_each_group_in="breakfast", test_method="bartlett")


# ---------------------------------------------------------------- owner's decision 2026-12-02: Hotelling's T-squared
@pytest.mark.parametrize("fast", ENGINES)
def test_compare_average_to_a_list_runs_hotelling_from_statsmodels(fast, capsys):
    from statsmodels.stats.multivariate import test_mvmean

    table, frame = _school(fast)
    got = table.compare_average_to(["marks", "sleep"], [60, 8]).as_pandas()
    said = capsys.readouterr().out
    used = frame.dropna(subset=["marks", "sleep"])
    want = test_mvmean(used[["marks", "sleep"]].to_numpy(float), [60.0, 8.0])
    assert got["statistic name"][0] == "Hotelling's T-squared"
    assert got["statistic"][0] == pytest.approx(want.t2, rel=1e-12)
    assert got["F"][0] == pytest.approx(want.statistic, rel=1e-12)
    assert got["p-value"][0] == pytest.approx(want.pvalue, rel=1e-12)
    assert [got["degrees of freedom 1"][0], got["degrees of freedom 2"][0]] == list(want.df)
    assert got["rows"][0] == len(used)
    assert f"{len(frame) - len(used)} rows" in said


@pytest.mark.parametrize("value, options, said", [
    ([60], {}, 'table.compare_average_to(["marks", "sleep"], [60, 60])'),
    (60, {}, "give a list of 2 numbers"),
    ([60, 8], {"sides": 1, "higher": "average"}, "no one-sided form"),
    # statsmodels batch 5 (approved 2026-12-03, 5.6): interval= is taken now (confint_mvmean); a one-column option that
    # stays refused takes its place, and the next test checks interval=90 as strictly
    ([60, 8], {"based_on": "ranks"}, "leave out based_on="),
])
def test_compare_average_to_a_list_stops_kindly(value, options, said):
    table, _ = _school()
    with pytest.raises(sdata.SimplydataError) as stop:
        table.compare_average_to(["marks", "sleep"], value, **options)
    assert said in str(stop.value)


def test_compare_average_to_a_list_takes_interval_for_the_interval_of_each_average():
    """statsmodels batch 5 (5.6): interval=90 gives the 90 % interval of each average, statsmodels confint_mvmean."""
    from statsmodels.stats.multivariate import confint_mvmean

    table, frame = _school()
    got = table.compare_average_to(["marks", "sleep"], [60, 8], interval=90).as_pandas()
    low, high, _ = confint_mvmean(frame[["marks", "sleep"]].dropna().to_numpy(float), alpha=0.1)
    assert [got["average of marks 90 % CI low"][0], got["average of sleep 90 % CI low"][0]] == pytest.approx(
        list(low), rel=1e-12)
    assert [got["average of marks 90 % CI high"][0], got["average of sleep 90 % CI high"][0]] == pytest.approx(
        list(high), rel=1e-12)


# ---------------------------------------------------------------- owner's decision 2026-12-02: one weighted rule
@pytest.mark.parametrize("fast", ENGINES)
def test_weights_of_2_and_2_0001_give_nearly_the_same_median_and_percentile(fast):
    import numpy as np
    import pandas as pd

    frame = pd.DataFrame({"x": [1.0, 4.0, 2.0, 8.0, 5.0, 3.0], "w": [2.0, 1.0, 2.0, 1.0, 1.0, 2.0]})
    close = frame.assign(w=frame["w"].where(frame["w"] != 2.0, 2.0001))
    with sdata.hide_answer_lines():
        whole, nearly = sdata.table(frame, fast=fast), sdata.table(close, fast=fast)
        assert whole.find_median_of("x", weights="w") == pytest.approx(nearly.find_median_of("x", weights="w"))
        assert whole.find_percentile_of("x", 30, weights="w") == pytest.approx(
            nearly.find_percentile_of("x", 30, weights="w"))
        assert whole.find_median_of("x", weights="w") == pytest.approx(
            float(np.percentile(frame["x"], 50, weights=frame["w"], method="inverted_cdf")), rel=1e-12)
        # weight_kind="frequency", chosen on purpose, still repeats the rows
        assert whole.find_median_of("x", weights="w", weight_kind="frequency") == pytest.approx(
            float(np.median(np.repeat(frame["x"], frame["w"].astype(int)))), rel=1e-12)
    with pytest.raises(sdata.SimplydataError, match="must be whole numbers"):
        nearly.find_median_of("x", weights="w", weight_kind="frequency")


# ---------------------------------------------------------------- owner's decision 2026-12-02: count_different_values_in
@pytest.mark.parametrize("fast", ENGINES)
def test_count_different_values_in_a_list_gives_one_row_per_column(fast):
    table = _marks(fast)
    frame = table.as_pandas()
    with sdata.hide_answer_lines():
        whole = table.count_different_values_in(["name", "subject"]).as_pandas()
        grouped = table.count_different_values_in(["name", "subject"], for_each_group_in="class").as_pandas()
    assert list(whole.columns) == ["column", "different values"]
    assert whole["different values"].tolist() == [frame["name"].nunique(), frame["subject"].nunique()]
    assert list(grouped.columns) == ["class", "column", "different values"]
    for column in ("name", "subject"):
        part = grouped[grouped["column"] == column]
        want = frame.groupby("class")[column].nunique()
        assert part["class"].tolist() == want.index.tolist()
        assert part["different values"].tolist() == want.tolist()


# ---------------------------------------------------------------- owner's decision 2026-12-02: answers on a scale
def test_count_each_answers_on_a_scale_say_percents_only_with_in_percent(capsys):
    levels = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]
    table = sdata.table(sdata.get_example("course_feedback").as_pandas())
    capsys.readouterr()
    table.count_each(columns=["teaching"], in_order=levels)
    counts = capsys.readouterr().out
    table.count_each(columns=["teaching"], in_order=levels, in_percent=True)
    percents = capsys.readouterr().out
    assert "% in the top two" not in counts and 'in_percent=True adds "percent <answer>"' in counts
    assert "% in the top two" in percents and "each percent is out of the answers given" in percents


# ---------------------------------------------------------------- rank 26 extended (owner, 2026-12-02)
@pytest.mark.parametrize("fast", ENGINES)
def test_find_interval_of_without_groups_keeps_the_column_name(fast):
    with sdata.hide_answer_lines():
        got = _marks(fast).find_interval_of("marks", "median", resamples=999)
    assert got.get_column_names() == ["marks", "marks 95 % CI low", "marks 95 % CI high", "count"]


def test_letters_and_survey_results_keep_the_column_name(needs_r):
    with sdata.hide_answer_lines():
        letters = _marks().compare_each_pair_of("marks", for_each_group_in="class", show="letters")
        schools = sdata.get_example("sampled_schools")
        schools.use_survey_design(weights="weight", strata="school_type", population_sizes="schools_of_type")
        average = schools.find_average_of("score_2000")
    assert letters.get_column_names() == ["group", "letters", "marks", "count"]
    assert average.get_column_names()[0] == "score_2000"


# ---------------------------------------------------------------- owner's decision 2026-12-02: group first, then column
@pytest.mark.parametrize("fast", ENGINES)
def test_find_summary_of_groups_rows_group_first_then_column(fast):
    table = _marks(fast)
    frame = table.as_pandas()
    with sdata.hide_answer_lines():
        got = table.find_summary_of(["marks", "hours"], for_each_group_in="class", show=["average", "count"]).as_pandas()
        joined = table.find_summary_of(["name", "subject"], for_each_group_in="class", show=["joined text"]).as_pandas()
    want = frame.groupby("class", sort=True)[["marks", "hours"]].mean()
    assert got["class"].tolist() == ["A", "A", "B", "B", "C", "C"]
    assert got["column"].tolist() == ["marks", "hours"] * 3
    assert got["average"].tolist() == pytest.approx([want.loc[g, c] for g in "ABC" for c in ("marks", "hours")],
                                                    rel=1e-12)
    assert joined["class"].tolist() == ["A", "A", "B", "B", "C", "C"]
    assert joined["column"].tolist() == ["name", "subject"] * 3


@pytest.mark.parametrize("test_method, name", [("barnard", "Barnard's"), ("boschloo", "Boschloo's")])
def test_compare_counts_of_one_sided_barnard_boschloo_says_not_available_yet(test_method, name):
    """R Exact::exact.test() has alternative=, so the stop must not say the test looks either way."""
    with pytest.raises(sdata.SimplydataError, match="cannot be used here") as stop:
        _farms().compare_counts_of("resistant", for_each_group_in="farm", test_method=test_method, sides=1,
                                   higher="b")
    said = str(stop.value)
    assert "either way" not in said
    assert f"a one-sided {name} test is not available in simplydata yet" in said
    assert 'table.compare_counts_of("resistant", for_each_group_in="farm", test_method="fisher", sides=1, higher="b")' in said
    assert 'table.compare_risks("resistant", for_each_group_in="farm", sides=1, higher="b")' in said


def test_compare_average_to_a_list_explains_hotelling_in_one_line(capsys):
    """Owner's decision 2026-12-02: the field term is kept, with one plain line in the printout."""
    table, _ = _school()
    table.compare_average_to(["marks", "sleep"], [60, 8])
    assert "Hotelling's T-squared is the several-columns version of the t-test's t." in capsys.readouterr().out


def test_box_m_and_hotelling_stop_kindly_when_a_column_repeats_another():
    # the repeat is found by statsmodels itself (no own rank check): a column made exactly from another stops plainly
    import numpy as np
    rng = np.random.default_rng(1)
    a = rng.normal(size=40)
    t = sdata.table({"a": a, "b": 2 * a + 1, "g": ["x", "y"] * 20})
    with pytest.raises(sdata.SimplydataError, match="made exactly from the others"):
        t.compare_spreads_of(["a", "b"], for_each_group_in="g")
    with pytest.raises(sdata.SimplydataError, match="made exactly from the others"):
        t.compare_average_to(["a", "b"], [0, 1])
