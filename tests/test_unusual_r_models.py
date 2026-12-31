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


@pytest.mark.parametrize("word", WORDS)
def test_an_infinite_value_is_named(make, word):
    outcome, call = WORDS[word]
    for name in ("x", outcome):
        with pytest.raises(SimplydataError, match=f'"{name}" holds 1 infinite value'):
            call(make(with_one(name, np.inf)))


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


@pytest.mark.parametrize("word", ["curve", "percentile", "crossed", "averages", "lasso"])
def test_a_constant_outcome_is_named(make, word):
    with pytest.raises(SimplydataError, match='Every number in "y" is the same'):
        WORDS[word][1](make(rows(y=[2.0] * N)))


def test_constant_shares_and_only_zeros_are_named(make):
    with pytest.raises(SimplydataError, match='Every share in "share" is the same'):
        WORDS["shares"][1](make(rows(share=[0.3] * N)))
    for word in ("zeros", "two steps", "mixed counts"):
        with pytest.raises(SimplydataError, match='Every count in "n" is 0'):
            WORDS[word][1](make(rows(n=[0] * N)))


def test_only_percents_look_like_percents(make):
    with pytest.raises(SimplydataError, match="shares above 0 and below 1") as stopped:
        WORDS["shares"][1](make(with_one("share", 1.0)))
    assert "percent" not in str(stopped.value)
    percents = rows()
    with pytest.raises(SimplydataError, match="look like percents"):
        WORDS["shares"][1](make(percents.assign(share=percents["share"] * 100)))


def test_what_r_cannot_fit_has_a_plain_sentence_first(needs_r):
    from simplydata._r import r_call

    with pytest.raises(SimplydataError) as stopped:
        r_call("stop('singular matrix 7')", packages=("stats",), x=[1.0])
    said = str(stopped.value)
    assert said.startswith("R could not work this out with these data") and "singular matrix 7" in said.split("R stopped with:")[1]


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
    error = found["standard error"].astype(float)
    assert error.isna().any() and found["95 % CI high"].isna().equals(error.isna())  # empty where R gives no error, only there
    log_ratio = next(c for c in found.columns if c.startswith("log "))
    with np.errstate(over="ignore"):
        want = np.exp(found[log_ratio] + 1.959963984540054 * error)  # infinite only where R's own numbers are that big
    np.testing.assert_allclose(found["95 % CI high"].astype(float), want, rtol=1e-9)


def test_the_cox_model_stands_when_only_its_check_fails(make, needs_r, capsys):
    found = make(rows(time=[5.0] * N)).explain_survival(using=["x"], **SURVIVAL).as_pandas()
    assert "check could not be worked out" in capsys.readouterr().out
    assert found["proportional hazards check p-value"].isna().all()
    from simplydata._r import r_call

    data = rows()
    hr = r_call("unname(exp(coef(survival::coxph(survival::Surv(time, died) ~ x))))", packages=("survival",),
                time=[5.0] * N, died=data["died"].to_numpy(dtype=float), x=data["x"].to_numpy())
    np.testing.assert_allclose(found["hazard ratio"].iloc[0], np.asarray(hr).ravel()[0], rtol=1e-6)
    found = make(rows()).explain_survival(using=["x"], **SURVIVAL).as_pandas()
    assert "check could not be worked out" not in capsys.readouterr().out
    assert found["proportional hazards check p-value"].notna().all()


def test_columns_that_are_not_crossed_are_not_called_crossed(make, needs_r, capsys):
    data = rows()
    make(data.assign(it=data["id"] // 2)).explain("y", using=["x"], grouped_by="id", crossed_with="it")
    assert 'meets only one "it" group' in capsys.readouterr().out
    WORDS["crossed"][1](make(data))
    assert 'crossed: each "id" group meets several "it" groups' in capsys.readouterr().out


def grouped_rows(outer, second, crossed):
    """12 groups, each with 3 groups inside (or crossed with 8), and outcomes in which outer and second differ or not."""
    rng = np.random.default_rng(8)
    a = np.repeat(np.arange(12), 24)
    b = np.tile(np.arange(8), 36) if crossed else np.tile(np.repeat(np.arange(3), 8), 12)
    eighth = np.tile(np.repeat(np.arange(3), 8), 12) if crossed else np.tile(np.arange(8), 36)  # the rows inside a cell
    level = outer * rng.permutation(np.linspace(-1.5, 1.5, 12))[a]
    level = level + second * (np.linspace(-1.5, 1.5, 8)[b] if crossed else np.array([-1.5, 0, 1.5])[b])
    even = ((a + b + 3 * eighth) % 8 + 0.5) / 8 if crossed else (eighth + 0.5) / 8  # spread alike in every group
    noise = pd.Series(rng.normal(size=len(a)))
    for group in ([a, b] if crossed else [a * 3 + b]):  # nothing is left between the groups
        noise = noise - noise.groupby(group).transform("mean")
    return pd.DataFrame({"a": [f"a{i}" for i in a], "b": [f"b{i}" for i in b], "x": rng.permutation(len(a)) / 100.0,
                         "y": level + noise, "count": np.floor(3 * np.exp(level) + 2 * even).astype(int),
                         "yes": np.where(even < 1 / (1 + np.exp(-level)), "yes", "no")})


@pytest.mark.parametrize("crossed", [False, True], ids=["inside", "crossed"])
@pytest.mark.parametrize("outcome", ["numbers", "counts", "yes or no"])
@pytest.mark.parametrize("outer, second", [(1, 0), (0, 1), (0, 0), (1, 1)])
def test_only_the_grouping_without_a_variance_is_named(make, needs_r, outcome, crossed, outer, second, capsys):
    if (outcome, crossed, outer, second) == ("yes or no", False, 0, 1):
        pytest.skip("lme4 stops at a variance of 1e-8 here, just above what R calls singular; see the next test")
    column = {"numbers": "y", "counts": "count", "yes or no": "yes"}[outcome]
    how = dict(grouped_by="a", crossed_with="b") if crossed else dict(grouped_by=["a", "b"])
    make(grouped_rows(outer, second, crossed)).explain(column, using=["x"], outcome=outcome, **how)
    out = capsys.readouterr().out
    notes = [line for line in out.splitlines() if "singular fit" in line]
    if outer and second:
        assert not notes, notes
        return
    assert len(notes) == 1, out
    first, other = 'the groups in "a"', 'the groups in "b"' if crossed else 'the "b" groups inside the "a" groups'
    without = "without grouped_by= and crossed_with=" if crossed else "without grouped_by="
    if not outer and not second:
        assert f"{first} and {other} cannot be told apart by these data, so the model is the same as {without}." in notes[0]
    else:
        none, rest = (other, first) if outer else (first, other)
        assert f"the variance between {none} is about 0" in notes[0]
        assert notes[0].endswith(f"The variance between {rest} is not 0, so the model is not the same as {without}.")


@pytest.mark.parametrize("kind, about_0", [("mixed", 1e-7), ("glmm", 1e-9)])
@pytest.mark.parametrize("second", ["inner", "crossed"])
def test_the_note_about_no_variance_for_each_kind_of_model(kind, about_0, second):
    from simplydata.table.models import _no_variance_note

    def note(first, other):
        fit = {"between": first, second: other, "singular": min(first, other) < 1e-8}
        return _no_variance_note(dict(kind=kind, grouping={second: "b"}, fit=dict(fit, within=2.0) if kind == "mixed" else fit), "a")

    name = 'the "b" groups inside the "a" groups' if second == "inner" else 'the groups in "b"'
    assert note(0.5, 0.5) is None
    assert f"the variance between {name} is about 0" in note(0.5, about_0) and "is not the same as" in note(0.5, about_0)
    assert 'the variance between the groups in "a" is about 0' in note(about_0, 0.5) and "is not the same as" in note(about_0, 0.5)
    assert f'the groups in "a" and {name} cannot be told apart' in note(0.0, about_0) and "is the same as" in note(0.0, about_0)


def test_own_slopes_keep_their_own_note(make, needs_r, capsys):
    make(grouped_rows(0, 0, False)).explain("y", using=["x"], grouped_by="a", own_slope_for="x")
    out = capsys.readouterr().out
    assert "the same as without grouped_by=" not in out and "the model without own_slope_for= may be enough" in out


@pytest.mark.parametrize("call", [
    lambda t: t.find_model_averages_of("o", for_each_group_in="g", using=["x"], outcome="ordered groups",
                                       in_order=["low", "mid", "high"]),
    lambda t: t.explain("o", using=["x", "g"], outcome="ordered groups", in_order=["low", "mid", "high"])],
    ids=["averages", "explain"])
def test_a_group_at_one_end_of_ordered_groups_is_named(make, needs_r, call, capsys):
    data = rows(o=np.random.default_rng(2).choice(["low", "mid", "high"], N))
    call(make(data))
    assert "have no end" not in capsys.readouterr().out
    for end, place in (("low", "lowest"), ("high", "highest")):
        call(make(data.assign(o=np.where(data["g"] == "b", end, data["o"]))))
        assert f'Note: every row of "g" b is in "{end}", the {place} group of "o"' in capsys.readouterr().out


def test_a_mixed_model_says_when_a_ratio_has_no_end(make, needs_r, capsys):
    make(none_in_b()).explain("n", using=["x", "g"], outcome="counts", grouped_by="id")
    assert "the rate ratio of" in capsys.readouterr().out
    make(rows()).explain("n", using=["x", "g"], outcome="counts", grouped_by="id")
    assert "cannot be estimated" not in capsys.readouterr().out


@pytest.mark.parametrize("how", [dict(grouped_by=["id", "same"]), dict(grouped_by="id", crossed_with="same")],
                         ids=["inside", "crossed"])
@pytest.mark.parametrize("outcome", ["numbers", "counts"])
def test_two_groupings_that_are_one_are_given_no_shares(make, needs_r, outcome, how, capsys):
    data = rows(same=[f"s{i // 10}" for i in range(N)])
    data["y"] = data["y"] + np.tile(np.repeat([0.0, 2.0, 5.0], 10), 4)
    data["n"] = data["n"] + np.tile(np.repeat([0, 2, 5], 10), 4)
    column = "y" if outcome == "numbers" else "n"
    make(data).explain(column, using=["x"], outcome=outcome, grouped_by="id")
    alone = capsys.readouterr().out
    try:
        make(data).explain(column, using=["x"], outcome=outcome, **how)
    except SimplydataError as stopped:  # statsmodels cannot always fit such a pair; then this is advice, not a raw error
        assert outcome == "numbers" and "cannot split the variance between the two" in str(stopped)
        return
    out = capsys.readouterr().out
    assert 'the data cannot split the variance between "id" and "same": only its sum is known' in out
    assert "groups inside them" not in out and "is about 0" not in out

    def number(text, before):
        return float(text.split(before)[1].split()[0].strip(",."))

    np.testing.assert_allclose(number(out, "only its sum is known,"), number(alone, "Variance between groups"), rtol=0.01)


def test_two_groupings_that_differ_keep_their_shares(make, capsys):
    data = rows()
    data["in"] = np.tile(["p", "q"], N // 2)
    make(data).explain("y", using=["x"], grouped_by=["id", "in"])
    out = capsys.readouterr().out
    assert 'between the "in" groups inside them' in out and "only its sum is known" not in out


TWO = dict(grouped_by=["id", "in"])
CYCLE = dict(using=["x", "month"], curve_for="month", repeats_every=12)
CURVES = dict(using=["x", "z", "g"], curve_for=["x", "z"])
ORDER = dict(outcome="ordered groups", in_order=["low", "mid", "high"])
STEPS = dict(using=["x", "z", "g"], test_method="step by step")
BAYES = dict(using=["x"], test_method="bayesian", with_seed=1)


def more_rows(**change):
    data = rows()
    more = {"in": np.tile(["p", "p", "q", "q"], N // 4), "month": np.arange(N) % 12 + 1.0,
            "o": np.tile(["low", "mid", "high"], N // 3)}
    return data.assign(**{k: v for k, v in more.items() if k not in data}).assign(**change)


SECOND_ROUND = {  # the data, the call, and what the advice names
    "satterthwaite, x": ({"x": np.inf}, lambda t: t.explain("y", using=["x"], grouped_by="id", p_value_by="satterthwaite"),
                         '"x" holds 1 infinite'),
    "satterthwaite, y": ({"y": np.inf}, lambda t: t.explain("y", using=["x"], grouped_by="id", p_value_by="satterthwaite"),
                         '"y" holds 1 infinite'),
    "satterthwaite, constant": ({"y": 2.0}, lambda t: t.explain("y", using=["x"], grouped_by="id",
                                                              p_value_by="satterthwaite"), "is the same"),
    "nested, x": ({"x": np.inf}, lambda t: t.explain("y", using=["x"], **TWO), '"x" holds 1 infinite'),
    "nested, y": ({"y": np.inf}, lambda t: t.explain("y", using=["x"], **TWO), '"y" holds 1 infinite'),
    "nested, constant": ({"y": 2.0}, lambda t: t.explain("y", using=["x"], **TWO), "is the same"),
    "nested counts, constant": ({"n": 3}, lambda t: t.explain("n", using=["x"], outcome="counts", **TWO),
                                'Every count in "n" is the same'),
    "nested counts, time": ({"time": np.inf}, lambda t: t.explain("n", using=["x"], outcome="counts", time="time", **TWO),
                            '"time" holds 1 infinite'),
    "ordered averages": ({"x": np.inf}, lambda t: t.find_model_averages_of("o", for_each_group_in="g", using=["x"], **ORDER),
                         '"x" holds 1 infinite'),
    "step by step, x": ({"x": np.inf}, lambda t: t.find_columns_that_predict("y", **STEPS), '"x" holds 1 infinite'),
    "step by step, y": ({"y": np.inf}, lambda t: t.find_columns_that_predict("y", **STEPS), '"y" holds 1 infinite'),
    "step by step, zeros": ({"n": 0}, lambda t: t.find_columns_that_predict("n", outcome="counts", **STEPS), "is 0"),
    "cycle, x": ({"x": np.inf}, lambda t: t.explain("y", **CYCLE), '"x" holds 1 infinite'),
    "cycle, month": ({"month": np.inf}, lambda t: t.explain("y", **CYCLE), '"month" holds 1 infinite'),
    "cycle, constant": ({"y": 2.0}, lambda t: t.explain("y", **CYCLE), "is the same"),
    "two curves, y": ({"y": np.inf}, lambda t: t.explain("y", **CURVES), '"y" holds 1 infinite'),
    "crossed, one group": ({"it": "only"}, lambda t: t.explain("y", using=["x"], grouped_by="id", crossed_with="it"),
                           'crossed_with="it" needs at least 2 groups'),
    "bayesian, x": ({"x": np.inf}, lambda t: t.explain("y", **BAYES), '"x" holds 1 infinite'),
    "bayesian, y": ({"y": np.inf}, lambda t: t.explain("y", **BAYES), '"y" holds 1 infinite'),
    "bayesian, constant": ({"y": 2.0}, lambda t: t.explain("y", **BAYES), "is the same"),
}


@pytest.mark.parametrize("case", SECOND_ROUND)
def test_more_models_give_advice_for_unusual_data(make, needs_r, case):
    change, call, words = SECOND_ROUND[case]
    data = more_rows()
    for name, value in change.items():
        if value == np.inf:
            data[name] = data[name].astype(float)
            data.loc[3, name] = value
        else:
            data[name] = value
    with pytest.raises(SimplydataError) as stopped:
        call(make(data))
    assert words in str(stopped.value) and "R stopped with" not in str(stopped.value)


@pytest.mark.parametrize("call", [lambda t: t.explain("y", **CURVES), lambda t: t.find_columns_that_predict("y", **STEPS)],
                         ids=["two curves", "step by step"])
def test_groups_1_and_text_1_give_advice(needs_r, call):  # pandas only: Polars keeps no numbers beside text
    data = more_rows(g=np.array([1, "1", "z"] * (N // 3), dtype=object))
    with pytest.raises(SimplydataError) as stopped:
        call(sdata.table(data))
    assert "R stopped with" not in str(stopped.value) and '"g"' in str(stopped.value)


EIGHT = {"x": [1.0, 2, 3, 4, 5, 6, 7, 8.5], "y": [1.0, 2, 2, 5, 3, 9, 4, 4], "a": list("aabbccdd")}


def test_groups_inside_groups_that_cannot_be_fitted(make, monkeypatch):
    from statsmodels.regression.mixed_linear_model import MixedLM

    def stops(*args, **options):
        raise np.linalg.LinAlgError("Singular matrix")

    monkeypatch.setattr(MixedLM, "fit", stops)
    data = pd.DataFrame(dict(EIGHT, b=list("ppppqqqq")))
    with pytest.raises(SimplydataError, match="cannot split the variance between the two, and the model cannot be fitted"):
        make(data).explain("y", using=["x"], grouped_by=["a", "b"])


def test_groups_inside_groups_at_the_edge_stop_or_are_answered_with_both_notes(make, capsys):
    """8 rows at the edge of what can be fitted: statsmodels finds a singular matrix with one maths library and a poor
    fit with another, so the computer decides which. Neither may pass for a sound answer."""
    data = pd.DataFrame(dict(EIGHT, b=list("ppppqqqq")))
    try:
        make(data).explain("y", using=["x"], grouped_by=["a", "b"])
    except SimplydataError as stopped:
        assert "cannot split the variance between the two, and the model cannot be fitted" in str(stopped)
    else:
        out = capsys.readouterr().out
        assert 'so the data cannot split the variance between "a" and "b"' in out
        assert "Note: the fit did not settle fully" in out


def test_a_singular_matrix_in_groups_inside_groups_gives_advice(make, monkeypatch):
    from statsmodels.regression.mixed_linear_model import MixedLM

    def stops(*args, **options):
        raise np.linalg.LinAlgError("Singular matrix")

    monkeypatch.setattr(MixedLM, "fit", stops)
    data = pd.DataFrame(dict(EIGHT, a=list("aaaabbbb"), b=list("ppqqppqq")))
    with pytest.raises(SimplydataError, match="too few rows for so many groups"):
        make(data).explain("y", using=["x"], grouped_by=["a", "b"])


def test_an_infinite_group_is_named(make):
    with pytest.raises(SimplydataError, match='"id" holds 1 infinite value'):
        make(with_one("id", np.inf)).explain("y", using=["x"], grouped_by="id")


def test_a_list_of_assignments_checks_its_seed_and_names():
    with pytest.raises(SimplydataError, match="the biggest seed is 2147483647"):
        sdata.make_random_assignments(how_many=12, groups=["A", "B"], with_seed=2**40)
    with pytest.raises(SimplydataError, match="holds an empty name"):
        sdata.make_random_assignments(how_many=12, groups=["A", None], with_seed=1)
