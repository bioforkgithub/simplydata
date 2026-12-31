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


def test_groups_inside_groups_keep_big_ids_apart(engine):
    found = []
    for ids in (BIG, SMALL):
        data = in_groups(ids)
        data["inside"] = [ids[i % 2] for i in range(len(data))]
        found.append(make(data, engine).explain("y", using=["x"], grouped_by=["id", "inside"]).as_pandas())
    pd.testing.assert_frame_equal(*found)


@pytest.mark.parametrize("method", ["satterthwaite", "kenward-roger"])
def test_other_p_values_keep_big_ids_apart(engine, needs_r, method):
    found = [make(in_groups(ids), engine).explain("y", using=["x"], grouped_by="id", p_value_by=method).as_pandas()
             for ids in (BIG, SMALL)]
    pd.testing.assert_frame_equal(*found)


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


def test_crossed_groups_of_a_yes_no_model_keep_big_ids_apart(engine, needs_r):
    found = [make(in_groups(ids), engine).explain("yes", using=["x"], outcome="yes or no", grouped_by="id",
                                                  crossed_with="other").as_pandas() for ids in (BIG, SMALL)]
    pd.testing.assert_frame_equal(*found)


ORDINARY = {
    "mixed": lambda t: t.explain("y", using=["x"], grouped_by="id"),
    "compared": lambda t: t.compare_models("y", using=["x"], against=["x", "z"], grouped_by="id"),
    "predicted": lambda t: t.add_predicted_column("y", using=["x"], grouped_by="id"),
    "check": lambda t: t.check_model_of("y", using=["x"], grouped_by="id"),
    "gee": lambda t: t.explain("y", using=["x"], grouped_by="id", effects="for the whole population"),
    "gee in time order": lambda t: t.explain("y", using=["x"], grouped_by="id", effects="for the whole population",
                                             within_groups="in time order"),
    "gee yes or no": lambda t: t.explain("yes", using=["x"], outcome="yes or no", grouped_by="id",
                                         effects="for the whole population"),
    "robust": lambda t: t.explain("y", using=["x"], robust_errors="id"),
    "robust, two columns": lambda t: t.explain("y", using=["x"], robust_errors=["id", "other"]),
    "robust counts": lambda t: t.explain("n", using=["x"], outcome="counts with any spread", robust_errors="id"),
    "matched": lambda t: t.explain("yes", using=["x"], outcome="yes or no", matched_by="id"),
}


def said_and_found(call, table, capsys):
    capsys.readouterr()
    found = call(table)
    found = found.as_pandas() if hasattr(found, "as_pandas") else pd.DataFrame()  # check_model_of gives a chart
    return capsys.readouterr().out.replace(".0 ", " ").replace('.0"', '"').replace(".0,", ","), found


@pytest.mark.parametrize("name", ORDINARY)
def test_ordinary_ids_give_what_they_gave_before(engine, name, capsys):
    """Ids 1 to 12 in mixed-up rows: as text 10 comes before 2. Ids that are decimals are still read as before, so the
    same ids as 1.0 to 12.0 are the reference: numbers, order of the rows and words are the same."""
    data = in_groups([i + 1 for i in range(12)]).sample(frac=1, random_state=4).reset_index(drop=True)
    data["z"], data["n"] = data["x"] ** 2, np.round(np.exp(data["x"] / 2) * 2).astype(int)
    whole = said_and_found(ORDINARY[name], make(data, engine), capsys)
    decimal = said_and_found(ORDINARY[name], make(data.astype({"id": float, "other": float}), engine), capsys)
    assert whole[0] == decimal[0]
    pd.testing.assert_frame_equal(whole[1], decimal[1], check_dtype=False)


def test_ordinary_crossed_ids_give_what_they_gave_before(engine, needs_r, capsys):
    data = in_groups([i + 1 for i in range(12)]).sample(frac=1, random_state=4).reset_index(drop=True)

    def crossed(table):
        return table.explain("y", using=["x"], grouped_by="id", crossed_with="other")

    whole = said_and_found(crossed, make(data, engine), capsys)
    decimal = said_and_found(crossed, make(data.astype({"id": float, "other": float}), engine), capsys)
    assert whole[0] == decimal[0]
    pd.testing.assert_frame_equal(whole[1], decimal[1], check_dtype=False)


# ---------------------------------------------------------------- a group without a yes, or with only counts of 0
def rare(engine, outcome="yes or no"):
    group = ["a"] * 60 + ["b"] * 60
    if outcome == "yes or no":
        return make({"g": group, "y": ["no"] * 60 + ["yes", "no", "no"] * 20}, engine)
    return make({"g": group, "y": [0] * 60 + [3, 0, 9, 1, 14, 2] * 10}, engine)


def test_risk_ratio_of_a_group_without_yes_is_not_trusted(engine, capsys):
    rare(engine).explain("y", using=["g"], outcome="yes or no", show="risk ratios")
    out, err = capsys.readouterr()
    assert "the risk ratios, their intervals and their p-values cannot be trusted" in out
    assert "RuntimeWarning" not in err


@pytest.mark.parametrize("outcome", ["counts", "counts (overdispersed)", "counts that vary a lot"])
def test_rate_ratio_of_a_group_with_only_zeros_is_not_trusted(engine, outcome, capsys):
    rare(engine, "counts").explain("y", using=["g"], outcome=outcome)
    assert "the rate ratios, their intervals and their p-values cannot be trusted" in capsys.readouterr().out


def test_no_such_note_when_the_effect_is_settled(engine, capsys):
    group = ["a"] * 60 + ["b"] * 60
    make({"g": group, "y": ["no"] * 59 + ["yes"] + ["yes", "no", "no"] * 20}, engine).explain(
        "y", using=["g"], outcome="yes or no", show="risk ratios")
    x = np.arange(40.0)  # steep: the first rows are predicted below 1e-8, the last ones settle the slope
    make({"x": x, "y": np.round(np.exp(0.8 * x - 24)).astype(int)}, engine).explain("y", using=["x"], outcome="counts")
    assert "cannot be trusted" not in capsys.readouterr().out


# ---------------------------------------------------------------- an infinite value has no p-value from resampling
def test_no_p_value_from_resampling_an_infinite_value(engine, capsys):
    data = make({"v": [1, 2, np.inf, 4, 5, 6.0], "w": [2, 3, 4, 5, 6, 8.0], "g": list("aaabbb")}, engine)
    results = [data.make_copy().compare_averages_of("v", for_each_group_in="g", p_value_by="shuffling"),
               data.make_copy().compare_before_and_after("v", "w", p_value_by="shuffling"),
               data.make_copy().compare_average_to("v", 3, p_value_by="bootstrap")]
    out = capsys.readouterr().out
    assert out.count("The p-value cannot be worked out") == 3
    assert "p < 0.0001" not in out and "exact" not in out
    assert all(np.isnan(r.as_pandas()["p-value"].iloc[0]) for r in results)
    with pytest.raises(SimplydataError, match="nothing to draw"):
        data.make_copy().compare_average_to("v", 3, p_value_by="bootstrap", with_picture=True)


def test_shuffling_without_infinite_values_equals_scipy(engine, capsys):
    from scipy import stats

    table = make({"v": [1, 2, 3, 4, 5, 6.0], "g": list("aaabbb")}, engine)
    found = table.compare_averages_of("v", for_each_group_in="g", p_value_by="shuffling").as_pandas()
    want = stats.permutation_test(([1, 2, 3], [4, 5, 6]), lambda x, y, axis: np.mean(x, axis=axis) - np.mean(y, axis=axis),
                                  vectorized=True).pvalue
    assert found["p-value"].iloc[0] == want == 0.1
    assert "the p-value is exact" in capsys.readouterr().out


# ---------------------------------------------------------------- infinite values, no spread, only zeros: advice
X = [1, 2, 3, 4, 5, 6, 7, 8.0]
Y = [2, 1, 4, 3, 6, 5, 8, 9.0]
G = list("aabbccdd")


@pytest.mark.parametrize("hit", ["x", "y"])
@pytest.mark.parametrize("call", [
    lambda t: t.explain("y", using=["x"]),
    lambda t: t.explain("y", using=["x"], grouped_by="g"),
    lambda t: t.compare_models("y", using=["x"], against=["x", "z"]),
    lambda t: t.check_model_of("y", using=["x"]),
    lambda t: t.add_predicted_column("y", using=["x"]),
    lambda t: t.fit_line(x="x", y="y"),
    lambda t: t.fit_curve(x="x", y="y"),
], ids=["explain", "grouped_by", "compare_models", "check_model_of", "add_predicted_column", "fit_line", "fit_curve"])
def test_infinite_value_in_a_model_gives_advice(engine, call, hit):
    data = {"x": list(X), "y": list(Y), "z": [1, 0, 1, 0, 0, 1, 1, 0], "g": G}
    data[hit][3] = np.inf
    with pytest.raises(SimplydataError, match=f'"{hit}" holds 1 infinite value .such as 1 / 0.'):
        call(make(data, engine))


@pytest.mark.parametrize("outcome", ["yes or no", "counts", "counts that vary a lot", "positive numbers"])
def test_infinite_value_in_other_outcomes_gives_advice(engine, outcome):
    y = [0, 1, 0, 1, 1, 0, 1, 1] if outcome == "yes or no" else [2, 1, 4, 3, 6, 5, 8, 9]
    with pytest.raises(SimplydataError, match='"x" holds 1 infinite value'):
        make({"x": X[:-1] + [np.inf], "y": y}, engine).explain("y", using=["x"], outcome=outcome)


@pytest.mark.parametrize("options", [{}, {"test_method": "step by step"}, {"outcome": "yes or no"}])
def test_choosing_columns_drops_no_column_for_an_infinite_value(engine, options):
    rng = np.random.default_rng(3)
    x, z = rng.normal(size=60), rng.normal(size=60)
    y = 2 * x + rng.normal(size=60)
    x[4] = np.inf  # glmnet then keeps x out without a word, though it is the column that predicts
    data = {"x": x, "z": z, "y": (y > 0).astype(int) if options.get("outcome") else y}
    with pytest.raises(SimplydataError, match='"x" holds 1 infinite value .such as 1 / 0., so no model can be fitted'):
        make(data, engine).find_columns_that_predict("y", using=["x", "z"], **options)


def test_infinite_value_in_a_row_that_is_skipped_stops_nothing(engine, capsys):
    data = {"x": X + [np.inf], "y": Y + [None]}
    with_it = make(data, engine).explain("y", using=["x"]).as_pandas()
    without = make({"x": X, "y": Y}, engine).explain("y", using=["x"]).as_pandas()
    pd.testing.assert_frame_equal(with_it, without)


def test_infinite_value_in_survival_gives_advice(engine):
    data = {"days": X, "died": [1, 0, 1, 1, 0, 1, 1, 0], "age": [50, 60, np.inf, 40, 55, 65, 45, 70]}
    with pytest.raises(SimplydataError, match='"age" holds 1 infinite value'):
        make(data, engine).explain_survival(time="days", event="died", using=["age"])


@pytest.mark.parametrize("outcome", ["counts", "counts (overdispersed)", "counts that vary a lot"])
def test_only_zeros_give_advice(engine, outcome):
    with pytest.raises(SimplydataError, match='Every count in "n" is 0'):
        make({"n": [0] * 8, "x": X}, engine).explain("n", using=["x"], outcome=outcome)


@pytest.mark.parametrize("value", [0.1, 1.0])
def test_a_column_without_a_spread_cannot_be_explained(engine, value, capsys):
    data = {"x": X, "y": [value] * 8}
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        make(data, engine).explain("y", using=["x"])
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        make(data, engine).fit_line(x="x", y="y")
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        make(data, engine).fit_curve(x="x", y="y")
    capsys.readouterr()
    make(data, engine).fit_formula("y = a + b * x")
    out = capsys.readouterr().out
    assert "no R squared" in out and "R squared = nan" not in out


def test_numbers_that_differ_by_rounding_only_are_the_same(engine, capsys):
    dust = [0.3, 0.1 + 0.2] * 4  # 0.30000000000000004: the model printed R squared -2.000
    for call in (lambda t: t.explain("y", using=["x"]), lambda t: t.explain("y", using=["x"], outcome="positive numbers"),
                 lambda t: t.fit_line(x="x", y="y"), lambda t: t.fit_curve(x="x", y="y")):
        with pytest.raises(SimplydataError, match='"y" is the same.* but for rounding in the last digits'):
            call(make({"x": X, "y": dust}, engine))
    make({"x": X, "y": [1e6 + v / 1e4 for v in Y]}, engine).explain("y", using=["x"])  # small but real differences stay
    assert "R squared = 0.869" in capsys.readouterr().out


@pytest.mark.parametrize("size, words", [(1e-170, "too close to 0"), (1e170, "too big")])
def test_numbers_whose_squares_do_not_fit_give_advice(engine, size, words):
    with pytest.raises(SimplydataError, match=words):
        make({"x": X, "y": [size * v for v in Y]}, engine).explain("y", using=["x"])


def test_a_formula_names_the_rows_it_skips(engine, capsys):
    table = make({"x": X, "y": Y[:-1] + [np.inf]}, engine)
    found = table.fit_formula("y = a + b * x").as_pandas()
    assert "Note: 1 row with an infinite value (such as 1 / 0) was skipped." in capsys.readouterr().out
    np.testing.assert_allclose(sorted(found["estimate"]), sorted(np.polyfit(X[:-1], Y[:-1], 1)), rtol=1e-6)


def test_numbers_too_close_for_their_size_are_named(engine):
    big = [1.7e9 + i for i in range(8)]
    with pytest.raises(SimplydataError, match='"x" are too big, or too close') as stopped:
        make({"x": big, "y": Y}, engine).explain("y", using=["x"])
    assert "from the others" not in str(stopped.value)
    with pytest.raises(SimplydataError, match="one can be made exactly from the others"):
        make({"x": X, "twice": [2 * v for v in X], "y": Y}, engine).explain("y", using=["x", "twice"])


def test_groups_written_the_same_way_give_advice():
    mixed = sdata.table({"g": [1, 1, 1, "1", "1", "1", "z", "z"], "v": Y})
    with pytest.raises(SimplydataError, match="turn_into_text"):
        mixed.make_copy().find_average_of("v", for_each_group_in="g")
    with pytest.raises(SimplydataError, match="turn_into_text"):
        mixed.make_copy().explain("v", using=["g"])


def test_interval_of_a_summary_names_the_infinite_value(engine):
    with pytest.raises(SimplydataError, match='"v" holds 1 infinite value'):
        make({"v": [1, 2, 3, 4, np.inf]}, engine).find_interval_of("v", summary="average")


# ---------------------------------------------------------------- the models that need R
@pytest.mark.parametrize("option", ["curve_for", "for_percentile"])
def test_infinite_or_constant_values_in_r_models_give_advice(engine, option):
    rng = np.random.default_rng(1)
    data = {"x": rng.normal(size=60), "y": rng.normal(size=60)}
    more = {"curve_for": "x"} if option == "curve_for" else {"for_percentile": 50}
    for name in ("x", "y"):
        bad = dict(data, **{name: np.append(data[name][:-1], np.inf)})
        with pytest.raises(SimplydataError, match=f'"{name}" holds 1 infinite value'):
            make(bad, engine).explain("y", using=["x"], **more)
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        make(dict(data, y=[0.1] * 60), engine).explain("y", using=["x"], **more)


@pytest.mark.parametrize("outcome", ["yes or no", "counts"])
def test_curve_model_with_a_group_without_yes_is_not_trusted(engine, needs_r, outcome, capsys):
    rng = np.random.default_rng(1)
    g, y = np.repeat(["a", "b"], 60), rng.integers(0, 2, 120)
    data = {"g": g, "x": rng.normal(size=120), "y": np.where(g == "a", 0, y)}
    make(data, engine).explain("y", using=["g", "x"], outcome=outcome, curve_for="x")
    assert "cannot be trusted" in capsys.readouterr().out
    make(dict(data, y=y), engine).explain("y", using=["g", "x"], outcome=outcome, curve_for="x")
    assert "cannot be trusted" not in capsys.readouterr().out


def test_two_step_counts_with_a_group_without_zeros_are_not_trusted(engine, needs_r, capsys):
    rng = np.random.default_rng(1)
    g, y = np.repeat(["a", "b"], 60), rng.poisson(1.5, 120)
    data = {"g": g, "y": np.where(g == "a", y + 1, y)}
    make(data, engine).explain("y", using=["g"], outcome="counts in two steps")
    assert "cannot be trusted" in capsys.readouterr().out
    make(dict(data, y=y), engine).explain("y", using=["g"], outcome="counts in two steps")
    assert "cannot be trusted" not in capsys.readouterr().out


def test_time_ratio_of_a_group_without_events_is_not_trusted(engine, needs_r, capsys):
    rng = np.random.default_rng(1)
    g, died = np.repeat(["a", "b", "c"], 30), rng.integers(0, 2, 90)
    data = {"g": g, "days": rng.exponential(10, 90) + 0.1, "died": np.where(g == "b", 0, died)}
    make(data, engine).explain_survival(time="days", event="died", using=["g"], distribution="weibull")
    assert 'there is no event in "g" b' in capsys.readouterr().out
    make(dict(data, died=died), engine).explain_survival(time="days", event="died", using=["g"], distribution="weibull")
    assert "there is no event" not in capsys.readouterr().out


def test_infinite_time_gives_advice(engine):
    data = {"days": X[:-1] + [np.inf], "died": [1, 0, 1, 1, 0, 1, 1, 0], "age": [50, 60, 44, 40, 55, 65, 45, 70]}
    with pytest.raises(SimplydataError, match='"days" holds 1 infinite value'):
        make(data, engine).explain_survival(time="days", event="died", using=["age"])


# ---------------------------------------------------------------- distributions
def test_fitted_distributions_say_what_they_cannot_know(capsys):
    from simplydata import SimplydataError as advice

    for size in (1e200, 1e-200):
        with pytest.raises(advice, match="squares do not fit a computer number"):
            sdata.table({"v": [size, 2 * size, 3 * size]}).fit_distribution_to("v", "normal")
    sdata.table({"v": [0.1, 1.5, 2, 2.5, 3, 3.1, 4, 4.4]}).fit_distribution_to("v", "t")
    assert "as good as a normal distribution" in capsys.readouterr().out
    sdata.table({"v": [0.1, 1.5, 2, 2.5, 3, 3.1, 4, 4.4]}).compare_shape_to("v", "exponential")
    out = capsys.readouterr().out
    assert "an exponential" in out and "a exponential" not in out


def test_a_share_for_a_middle_range_is_pointed_out(capsys):
    normal = sdata.distribution("normal", average=0, standard_deviation=1)
    low, high = normal.find_middle_range(0.95)
    assert "Note: 0.95 is read as 0.95 %. For the middle 95 %" in capsys.readouterr().out
    assert abs(high - 0.0119) < 1e-3
    normal.find_middle_range(95)
    assert "Note" not in capsys.readouterr().out
