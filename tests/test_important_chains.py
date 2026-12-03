"""The important chains: chains of words work as freely as pandas chains, and give pandas' answers.

Which chains are important comes from evidence, not guesses: how often each pattern appears in 951 real-world
programs (pandas, Polars, R, seaborn, matplotlib, statsmodels, NumPy, SciPy; the corpus of 2026-11-30), in the
walk-throughs of the packages' user guides, and in the chain sweep of 42,516 chains. The most common patterns:

  1. filter -> group -> summarise -> sort -> top rows       (group + summarise in 201 of the 951 programs)
  2. group -> summarise -> join back to the rows            (group statistics merged back)
  3. group -> summarise -> chart -> labels -> title -> save  (and the bars that summarise by themselves)
  4. fit a model -> read the results (effects, p-values, predictions) -> check it; tests and correlations
  5. read a file -> clean (empty cells, kinds, dates, text) -> summarise
  6. reshape (gather / spread) -> group, and group -> summarise -> spread
  7. join two tables (or add the rows of another) -> group -> summarise or test
  8. show_first_rows(n) / show_last_rows(n) -> the next word (decision D8: they give back the rows shown)
  9. top rows in each group; count each value -> sort -> top rows; several measures per group
 10. a part of a date -> group -> summarise

Every chain runs with every summary word that fits it, on several practice tables, on both engines (the normal
table, and the fast one: sdata.table(..., fast=True), Polars underneath), and its RESULT is compared with the
same job done in pandas (or statsmodels / SciPy) directly: the values, and the column names as the approved rules
say (D7: a group summary of one column keeps that column's name, as pandas groupby()[column].mean()).

A chain that a user reports as not working joins this file once it is fixed (the issue form "A chain that didn't
work").
"""

from __future__ import annotations

import functools
import math

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata

ENGINES = ["normal", "fast"]

# summary word -> (simplydata word, pandas groupby method)
SUMMARIES = {
    "average": ("find_average_of", "mean"),
    "total": ("find_total_of", "sum"),
    "median": ("find_median_of", "median"),
    "biggest": ("find_biggest_of", "max"),
    "smallest": ("find_smallest_of", "min"),
    "standard deviation": ("find_standard_deviation_of", "std"),
}
# the summaries a formula can use inside add_column(..., for_each_group_in=)
FORMULA_SUMMARIES = {"average": "mean", "total": "sum", "median": "median", "biggest": "max", "smallest": "min"}


@pytest.fixture(autouse=True)
def no_browser(monkeypatch):
    """No test may open a browser or a window."""
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: pytest.fail("a browser was opened"))
    monkeypatch.setattr(webbrowser, "open_new_tab", lambda *a, **k: pytest.fail("a browser was opened"))


@functools.lru_cache(maxsize=None)
def _example(name):
    return sdata.get_example(name).as_pandas()


def example(name) -> pd.DataFrame:
    """The practice table as plain pandas, for the pandas side of each test."""
    return _example(name).copy()


def start(data, engine):
    """The same data as a simplydata table on the chosen engine."""
    if isinstance(data, str):
        data = example(data)
    return sdata.table(data.copy() if isinstance(data, pd.DataFrame) else data, fast=engine == "fast")


def frame(result) -> pd.DataFrame:
    return result.as_pandas().reset_index(drop=True)


def plain(values):
    """Values of a column as plain Python values, empty cells as None."""
    return [None if (v is None or (isinstance(v, float) and math.isnan(v)) or v is pd.NaT) else
            (v.item() if hasattr(v, "item") else v) for v in values]


def same_frame(got, want: pd.DataFrame):
    """The simplydata result has the columns of the pandas result, in that order, and the same values, row by row."""
    got = frame(got) if not isinstance(got, pd.DataFrame) else got.reset_index(drop=True)
    want = want.reset_index(drop=True)
    assert list(got.columns) == list(want.columns)
    assert len(got) == len(want)
    for column in want.columns:
        w = want[column]
        if pd.api.types.is_numeric_dtype(w) and not pd.api.types.is_bool_dtype(w):
            assert got[column].astype(float).tolist() == pytest.approx(w.astype(float).tolist(), nan_ok=True,
                                                                        rel=1e-9, abs=1e-9), column
        else:
            assert plain(got[column]) == plain(w), column


def same_summary(got, want: pd.DataFrame, keys, value):
    """A group summary: the columns are the group columns and the value column (D7), the values in the same order,
    and each group has the same value (rows that tie may come in another order)."""
    got = frame(got)
    want = want.reset_index(drop=True)
    assert list(got.columns) == [*keys, value]
    assert len(got) == len(want)
    assert got[value].astype(float).tolist() == pytest.approx(want[value].astype(float).tolist(), nan_ok=True)
    as_dict = lambda f: {tuple(plain(row[:-1])): (np.nan if row[-1] is None else float(row[-1]))
                         for row in map(list, zip(*[plain(f[k]) for k in keys], plain(f[value])))}
    assert as_dict(got) == pytest.approx(as_dict(want), nan_ok=True)


def pandas_summary(df, keys, value, how):
    keys = [keys] if isinstance(keys, str) else list(keys)
    if how == "count":
        return df.groupby(keys).size().rename(value).reset_index()
    return getattr(df.groupby(keys)[value], how)().reset_index()


def chain_id(*parts):
    return " -> ".join(str(p) for p in parts)


# ================================================================ 1. filter -> group -> summarise -> sort -> top rows
# each practice table: the group column, the value column, how many top rows, and one filter of each style
TABLES = {
    "marks": dict(group="class", value="marks", top=2, filters=[
        ("is_above", ("hours",), dict(is_above=5), lambda d: d["hours"] > 5),
        ("is_between", ("marks",), dict(is_between=[50, 80]), lambda d: d["marks"].between(50, 80)),
        ("is_equal_to", ("subject",), dict(is_equal_to="Maths"), lambda d: d["subject"] == "Maths"),
        ("is_one_of", ("subject",), dict(is_one_of=["Maths", "English"]),
         lambda d: d["subject"].isin(["Maths", "English"])),
        ("starts_with", ("subject",), dict(starts_with="S"), lambda d: d["subject"].str.startswith("S")),
        ("written", ("hours > 4 and subject != 'English'",), {},
         lambda d: (d["hours"] > 4) & (d["subject"] != "English")),
    ]),
    # sleep has empty cells: the summaries leave them out, as pandas does
    "school": dict(group="school", value="sleep", top=5, filters=[
        ("is_above", ("hours",), dict(is_above=3), lambda d: d["hours"] > 3),
        ("is_between", ("marks",), dict(is_between=[40, 70]), lambda d: d["marks"].between(40, 70)),
        ("is_equal_to", ("breakfast",), dict(is_equal_to="yes"), lambda d: d["breakfast"] == "yes"),
        ("is_one_of", ("class",), dict(is_one_of=["red", "blue"]), lambda d: d["class"].isin(["red", "blue"])),
        ("starts_with", ("pupil",), dict(starts_with="P0"), lambda d: d["pupil"].str.startswith("P0")),
        ("written", ("marks >= 50 or days_absent < 2",), {}, lambda d: (d["marks"] >= 50) | (d["days_absent"] < 2)),
    ]),
    "weather": dict(group="city", value="temperature", top=2, filters=[
        ("is_above", ("rain",), dict(is_above=20), lambda d: d["rain"] > 20),
        ("is_between", ("month_number",), dict(is_between=[3, 9]), lambda d: d["month_number"].between(3, 9)),
        ("is_equal_to", ("month",), dict(is_equal_to="Jul"), lambda d: d["month"] == "Jul"),
        ("is_one_of", ("month",), dict(is_one_of=["Jan", "Feb", "Dec"]),
         lambda d: d["month"].isin(["Jan", "Feb", "Dec"])),
        ("starts_with", ("month",), dict(starts_with="J"), lambda d: d["month"].str.startswith("J")),
        ("written", ("rain >= 20 or temperature < 5",), {}, lambda d: (d["rain"] >= 20) | (d["temperature"] < 5)),
    ]),
}


def _filter_text(args, kwargs):
    shown = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()]
    return f"keep_rows_where({', '.join(shown)})"


def _filter_cases():
    for name, spec in TABLES.items():
        for style, args, kwargs, mask in spec["filters"]:
            for summary in [*SUMMARIES, "count"]:
                for engine in ENGINES:
                    word = "count_rows" if summary == "count" else SUMMARIES[summary][0]
                    yield pytest.param(name, args, kwargs, mask, summary, engine,
                                       id=chain_id(name, _filter_text(args, kwargs),
                                                   f"{word}(per {spec['group']})", "sort_by(biggest_first)",
                                                   f"keep_first_rows({spec['top']})", engine))


@pytest.mark.parametrize("name, args, kwargs, mask, summary, engine", list(_filter_cases()))
def test_filter_group_summarise_sort_top_rows(name, args, kwargs, mask, summary, engine):
    spec = TABLES[name]
    group, value, top = spec["group"], spec["value"], spec["top"]
    table = start(name, engine).keep_rows_where(*args, **kwargs)
    if summary == "count":
        got = table.count_rows(for_each_group_in=group).sort_by("count", biggest_first=True).keep_first_rows(top)
        value, how = "count", "count"
    else:
        word, how = SUMMARIES[summary]
        got = getattr(table, word)(value, for_each_group_in=group).sort_by(value, biggest_first=True) \
            .keep_first_rows(top)
    df = example(name)
    want = pandas_summary(df[mask(df)], group, value, how).sort_values(value, ascending=False, kind="stable") \
        .head(top)
    same_summary(got, want, [group], value)


# two group columns: group -> summarise -> sort -> top rows
TWO_KEYS = {"marks": (["class", "subject"], "marks", 4), "school": (["school", "class"], "marks", 6),
            "weather": (["city", "month"], "rain", 5)}


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f"{SUMMARIES[s][0]}(per {' and '.join(TWO_KEYS[n][0])})",
                                      "sort_by(biggest_first)", f"keep_first_rows({TWO_KEYS[n][2]})", e))
    for n in TWO_KEYS for s in SUMMARIES for e in ENGINES])
def test_group_by_two_columns_summarise_sort_top_rows(name, summary, engine):
    keys, value, top = TWO_KEYS[name]
    word, how = SUMMARIES[summary]
    got = getattr(start(name, engine), word)(value, for_each_group_in=keys).sort_by(value, biggest_first=True) \
        .keep_first_rows(top)
    want = pandas_summary(example(name), keys, value, how).sort_values(value, ascending=False, kind="stable") \
        .head(top)
    same_summary(got, want, keys, value)


# ================================================================ 2. group -> summarise -> join back to the rows
JOIN_BACK = {"marks": ("class", "marks"), "school": ("class", "marks"), "weather": ("city", "temperature"),
             "growth": ("country", "population")}


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f"join_with({SUMMARIES[s][0]}(per {JOIN_BACK[n][0]}))",
                                      "add_column(gap, by_subtracting)", e))
    for n in JOIN_BACK for s in SUMMARIES for e in ENGINES])
def test_group_summary_joined_back_to_the_rows(name, summary, engine):
    group, value = JOIN_BACK[name]
    word, how = SUMMARIES[summary]
    per_group = getattr(start(name, engine), word)(value, for_each_group_in=group) \
        .rename_column(value, to="group_value")
    got = start(name, engine).join_with(per_group, using=group) \
        .add_column("gap", by_subtracting=[value, "group_value"])
    df = example(name)
    want = df.merge(getattr(df.groupby(group)[value], how)().rename("group_value").reset_index(), on=group)
    want["gap"] = want[value] - want["group_value"]
    same_frame(got, want)


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f'add_column("group_value", "{s}({JOIN_BACK[n][1]})", '
                                         f"for_each_group_in={JOIN_BACK[n][0]})", "sort_by(group_value)", e))
    for n in JOIN_BACK for s in FORMULA_SUMMARIES for e in ENGINES])
def test_group_summary_as_a_new_column_then_sort(name, summary, engine):
    group, value = JOIN_BACK[name]
    got = start(name, engine).add_column("group_value", f"{summary}({value})", for_each_group_in=group) \
        .sort_by("group_value", value, biggest_first=True)
    df = example(name)
    df["group_value"] = df.groupby(group)[value].transform(FORMULA_SUMMARIES[summary])
    want = df.sort_values(["group_value", value], ascending=False, kind="stable")
    same = frame(got)
    assert list(same.columns) == list(want.columns)
    assert same["group_value"].tolist() == pytest.approx(want["group_value"].tolist())
    assert same[value].tolist() == pytest.approx(want[value].tolist())
    pairs = lambda f: sorted(zip(f[group], f["group_value"].astype(float).round(6)))
    assert pairs(same) == pairs(want)


# ================================================================ 3. group -> summarise -> chart -> labels -> title -> save
CHARTS = {"marks": ("class", "marks"), "weather": ("city", "temperature")}
BAR_SHOWS = {"average": "mean", "total": "sum", "median": "median", "biggest": "max", "smallest": "min",
             "standard deviation": "std"}


def bars_drawn(chart):
    """The bars of the chart, read from the matplotlib Figure: {x label: height}, with the axis labels and title."""
    import matplotlib.pyplot as plt

    fig = chart.as_matplotlib()
    try:
        ax = fig.axes[0]
        ticks = {round(float(p)): t.get_text() for p, t in zip(ax.get_xticks(), ax.get_xticklabels())}
        heights = {ticks[round(p.get_x() + p.get_width() / 2)]: p.get_height() for p in ax.patches}
        return heights, ax.get_xlabel(), ax.get_ylabel(), ax.get_title()
    finally:
        plt.close(fig)


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f"{SUMMARIES[s][0]}(per {CHARTS[n][0]})", "start_chart", "draw_bars",
                                      "label_x", "label_y", "write_title_on_top", "save", e))
    for n in CHARTS for s in SUMMARIES for e in ENGINES])
def test_group_summary_chart_labels_title_save(name, summary, engine, tmp_path):
    group, value = CHARTS[name]
    word, how = SUMMARIES[summary]
    chart = getattr(start(name, engine), word)(value, for_each_group_in=group).start_chart() \
        .draw_bars(x=group, y=value).label_x(group.title()).label_y(f"{summary} of {value}") \
        .write_title_on_top(f"The {summary} {value} in each {group}")
    chart.save(tmp_path / "chart.png")
    assert (tmp_path / "chart.png").stat().st_size > 0
    heights, x_label, y_label, title = bars_drawn(chart)
    want = getattr(example(name).groupby(group)[value], how)()
    assert heights == pytest.approx(want.to_dict())
    assert (x_label, y_label, title) == (group.title(), f"{summary} of {value}", f"The {summary} {value} in each {group}")


@pytest.mark.parametrize("name, show, engine", [
    pytest.param(n, s, e, id=chain_id(n, "start_chart", f'draw_bars(x={CHARTS[n][0]}, y={CHARTS[n][1]}, show="{s}")',
                                      "write_title_on_top", e))
    for n in CHARTS for s in BAR_SHOWS for e in ENGINES])
def test_bars_that_summarise_by_themselves(name, show, engine):
    """seaborn barplot(estimator=...): the bars summarise the rows of each group."""
    group, value = CHARTS[name]
    chart = start(name, engine).start_chart().draw_bars(x=group, y=value, show=show).write_title_on_top("Bars")
    heights, _, _, title = bars_drawn(chart)
    assert heights == pytest.approx(getattr(example(name).groupby(group)[value], BAR_SHOWS[show])().to_dict())
    assert title == "Bars"


# ================================================================ 4. fit a model -> read the results -> check it
# the fit measures of a least-squares model, the rows of explain(..., show="how well it fits") (approved 2026-12-01;
# until then, D2a of 2026-11-30, they were rows under the terms)
FIT_ROWS_LEAST_SQUARES = ["R squared", "adjusted R squared", "model as a whole", "AIC", "BIC", "rows"]
MODELS = {"marks": ("marks", ["hours"]), "school": ("marks", ["hours", "breakfast"]),
          "growth": ("population", ["year"]), "weather": ("temperature", ["rain", "month_number"])}


def _statsmodels_terms(df, y, xs):
    import statsmodels.formula.api as smf

    fit = smf.ols(f"{y} ~ {' + '.join(xs)}", data=df).fit()
    names = {"Intercept": "(intercept)"}
    for x in xs:
        if df[x].dtype.kind in "OUS" or pd.api.types.is_string_dtype(df[x]):
            for level in sorted(df[x].dropna().unique())[1:]:
                names[f"{x}[T.{level}]"] = f"{x} ({level})"
    return fit, {names.get(k, k): k for k in fit.params.index}


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'explain("{MODELS[n][0]}", using={MODELS[n][1]})',
                                   "read effects, standard errors and p-values", e))
    for n in MODELS for e in ENGINES])
def test_fit_a_model_then_read_its_effects_and_p_values(name, engine):
    y, xs = MODELS[name]
    got = frame(start(name, engine).explain(y, using=xs))
    fit, terms = _statsmodels_terms(example(name), y, xs)
    # one row per term, as statsmodels params; the fit measures come from show="how well it fits" (2026-12-01)
    measures = frame(start(name, engine).explain(y, using=xs, show="how well it fits"))
    assert sorted(got["term"]) == sorted(terms)  # the same terms (statsmodels lists group columns first)
    assert got["estimate"].tolist() == pytest.approx([fit.params[terms[t]] for t in got["term"]])
    assert got["standard error"].tolist() == pytest.approx([fit.bse[terms[t]] for t in got["term"]])
    assert got["p-value"].tolist() == pytest.approx([fit.pvalues[terms[t]] for t in got["term"]], rel=1e-6)
    assert measures["measure"].tolist() == FIT_ROWS_LEAST_SQUARES
    by_name = measures.set_index("measure")
    assert by_name.loc["R squared", "value"] == pytest.approx(fit.rsquared)
    assert by_name.loc["model as a whole", "p-value"] == pytest.approx(fit.f_pvalue, rel=1e-6)


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'explain("{MODELS[n][0]}", using={MODELS[n][1]})',
                                   'keep_rows_where("term", is_not_equal_to="(intercept)")', 'sort_by("p-value")',
                                   'get_column("term")', e))
    for n in MODELS for e in ENGINES])
def test_fit_a_model_then_chain_on_its_table_of_effects(name, engine):
    y, xs = MODELS[name]
    got = start(name, engine).explain(y, using=xs).keep_rows_where("term", is_not_equal_to="(intercept)") \
        .sort_by("p-value").get_column("term")
    fit, terms = _statsmodels_terms(example(name), y, xs)
    want = fit.pvalues.drop("Intercept").sort_values(kind="stable")
    back = {v: k for k, v in terms.items()}
    # only the terms, in statsmodels' p-value order (the fit measures are not rows of this table since 2026-12-01)
    assert got == [back[k] for k in want.index]


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'add_predicted_column("{MODELS[n][0]}", using={MODELS[n][1]})',
                                   'add_column("residual", by_subtracting)', 'find_standard_deviation_of("residual")', e))
    for n in MODELS for e in ENGINES])
def test_fit_a_model_then_predict_and_check_the_residuals(name, engine):
    y, xs = MODELS[name]
    table = start(name, engine).add_predicted_column(y, using=xs) \
        .add_column("residual", by_subtracting=[y, f"predicted {y}"])
    fit, _ = _statsmodels_terms(example(name), y, xs)
    assert table.get_column(f"predicted {y}").as_numpy().tolist() == pytest.approx(fit.fittedvalues.tolist())
    assert table.find_standard_deviation_of("residual") == pytest.approx(fit.resid.std())
    assert table.find_average_of("residual") == pytest.approx(0, abs=1e-8)


@pytest.mark.parametrize("engine", ENGINES)
def test_filter_then_fit_a_yes_or_no_model_then_read_the_odds_ratios(engine):
    import statsmodels.formula.api as smf

    got = frame(start("trial", engine).keep_rows_where("age", is_at_least=60)
                .explain("died", using=["age", "treatment"], outcome="yes or no"))
    df = example("trial")
    df = df[df["age"] >= 60].assign(died=lambda d: (d["died"] == "yes").astype(int))
    fit = smf.logit("died ~ age + treatment", data=df).fit(disp=0)
    terms = {"(intercept)": "Intercept", "age": "age", "treatment (usual care)": "treatment[T.usual care]"}
    # one row per term; the fit measures come from show="how well it fits" (approved 2026-12-01)
    measures = frame(start("trial", engine).keep_rows_where("age", is_at_least=60)
                     .explain("died", using=["age", "treatment"], outcome="yes or no", show="how well it fits"))
    assert got["term"].tolist() == list(terms)
    assert got["odds ratio"].tolist() == pytest.approx([np.exp(fit.params[terms[t]]) for t in terms], rel=1e-6)
    assert got["p-value"].tolist() == pytest.approx([fit.pvalues[terms[t]] for t in terms], rel=1e-5)
    assert measures["measure"].tolist() == ["residual deviance", "deviance with no columns", "model as a whole",
                                            "pseudo R squared", "AIC", "BIC", "rows"]
    by_name = measures.set_index("measure")
    assert by_name.loc["pseudo R squared", "value"] == pytest.approx(fit.prsquared, rel=1e-6)
    assert by_name.loc["model as a whole", "p-value"] == pytest.approx(fit.llr_pvalue, rel=1e-5)


TWO_GROUPS = {"marks": ("marks", "class", ("class", dict(is_one_of=["A", "B"]))),
              "school": ("marks", "breakfast", None),
              "trial": ("age", "treatment", None),
              "weather": ("temperature", "city", ("city", dict(is_not_equal_to="Frostby")))}


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, *(["keep_rows_where(two groups)"] if TWO_GROUPS[n][2] else []),
                                   f'compare_averages_of("{TWO_GROUPS[n][0]}", for_each_group_in="{TWO_GROUPS[n][1]}")',
                                   'get_column("p-value")', e))
    for n in TWO_GROUPS for e in ENGINES])
def test_filter_then_compare_two_averages_then_read_the_p_value(name, engine):
    from scipy import stats

    value, group, keep = TWO_GROUPS[name]
    table = start(name, engine)
    df = example(name)
    if keep:
        table = table.keep_rows_where(keep[0], **keep[1])
        df = df[df[keep[0]].isin(keep[1]["is_one_of"])] if "is_one_of" in keep[1] else \
            df[df[keep[0]] != keep[1]["is_not_equal_to"]]
    result = table.compare_averages_of(value, for_each_group_in=group)
    first, second = sorted(df[group].unique())
    want = stats.ttest_ind(df.loc[df[group] == first, value], df.loc[df[group] == second, value], equal_var=False)
    assert result.get_column("p-value").as_numpy().tolist() == pytest.approx([want.pvalue])
    assert result.get_column("statistic").as_numpy().tolist() == pytest.approx([want.statistic])


CORRELATIONS = {"marks": ("hours", "marks", "subject", "Maths"), "school": ("hours", "marks", "breakfast", "yes"),
                "weather": ("rain", "temperature", "city", "Frostby"), "clinic": ("crp", "procalcitonin", "ward",
                                                                                   "ward A")}


@pytest.mark.parametrize("name, method, engine", [
    pytest.param(n, m, e, id=chain_id(n, f'keep_rows_where("{CORRELATIONS[n][2]}", is_equal_to="{CORRELATIONS[n][3]}")',
                                      f'find_correlation_between("{CORRELATIONS[n][0]}", "{CORRELATIONS[n][1]}"'
                                      + (f', test_method="{m}")' if m != "pearson" else ")"), e))
    for n in CORRELATIONS for m in ("pearson", "spearman") for e in ENGINES])
def test_filter_then_correlation(name, method, engine):
    from scipy import stats

    x, y, column, level = CORRELATIONS[name]
    table = start(name, engine).keep_rows_where(column, is_equal_to=level)
    got = table.find_correlation_between(x, y) if method == "pearson" else \
        table.find_correlation_between(x, y, test_method=method)
    df = example(name)
    df = df[df[column] == level]
    want = stats.pearsonr(df[x], df[y])[0] if method == "pearson" else stats.spearmanr(df[x], df[y])[0]
    assert float(got) == pytest.approx(want)


# ================================================================ 5. read a file -> clean -> summarise
MESSY = {
    # name: group, value, date column, how the text of the group column is spoiled
    "shop": ("shop", "sales", "date", {"Northgate": "  northgate ", "Southside": "SOUTHSIDE"}),
    "river": ("station", "nitrate", "date", {"Station A": " station  a", "Station B": "STATION B  "}),
}


def _messy_file(name, folder):
    """The practice table written as a messy CSV file: spoiled text, a number column with a word in it, dates as
    text, and the empty cells the table already has."""
    group, value, date, spoil = MESSY[name]
    df = example(name)
    df[group] = df[group].map(spoil)
    df[value] = df[value].astype(object)
    df.loc[df.index[[3, 10, 40]], value] = "missing"
    df[date] = df[date].dt.strftime("%Y-%m-%d")
    path = folder / f"{name}.csv"
    df.to_csv(path, index=False)
    return path


@pytest.mark.parametrize("name, empty, summary, engine", [
    pytest.param(n, how, s, e, id=chain_id(f"sdata.table({n}.csv)", f"remove_extra_spaces_in({MESSY[n][0]})",
                                           f"turn_into_lowercase({MESSY[n][0]})", f"turn_into_numbers({MESSY[n][1]})",
                                           "turn_into_dates(date)", "add_column_with_part_of_date(month)",
                                           how, f"{SUMMARIES[s][0]}(per {MESSY[n][0]} and month)", e))
    for n in MESSY for how in ("fill_empty_cells_in(with_value=0)", "remove_rows_with_empty_cells_in")
    for s in SUMMARIES for e in ENGINES])
def test_read_a_file_clean_it_then_summarise(name, empty, summary, engine, tmp_path):
    group, value, date, _ = MESSY[name]
    word, how = SUMMARIES[summary]
    path = _messy_file(name, tmp_path)
    table = sdata.table(str(path), fast=engine == "fast").remove_extra_spaces_in(group).turn_into_lowercase(group) \
        .turn_into_numbers(value).turn_into_dates(date) \
        .add_column_with_part_of_date("month", from_column=date, part="month")
    table = table.fill_empty_cells_in(value, with_value=0) if empty.startswith("fill") else \
        table.remove_rows_with_empty_cells_in(value)
    got = getattr(table, word)(value, for_each_group_in=[group, "month"])

    df = pd.read_csv(path)
    df[group] = df[group].str.strip().str.replace(r"\s+", " ", regex=True).str.lower()
    df[value] = pd.to_numeric(df[value], errors="coerce")
    df[date] = pd.to_datetime(df[date])
    df["month"] = df[date].dt.month
    df = df.fillna({value: 0}) if empty.startswith("fill") else df.dropna(subset=[value])
    same_summary(got, pandas_summary(df, [group, "month"], value, how), [group, "month"], value)


# ================================================================ 6. reshape -> group, and group -> summarise -> spread
@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id('weather', 'gather_into_rows(["temperature", "rain", "wind_speed"])',
                                   f'{SUMMARIES[s][0]}("value", per city and column)', e))
    for s in SUMMARIES for e in ENGINES])
def test_gather_into_rows_then_group_summary(summary, engine):
    word, how = SUMMARIES[summary]
    measured = ["temperature", "rain", "wind_speed"]
    got = getattr(start("weather", engine).gather_into_rows(measured), word)("value",
                                                                             for_each_group_in=["city", "column"])
    long = example("weather").melt(id_vars=[c for c in example("weather").columns if c not in measured],
                                   value_vars=measured, var_name="column", value_name="value")
    same_summary(got, pandas_summary(long, ["city", "column"], "value", how), ["city", "column"], "value")


@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id('clinic', 'gather_into_rows(starts_with="pain_week_", names_to="week", '
                                             'values_to="pain")', f'{SUMMARIES[s][0]}("pain", per ward and week)',
                                   'sort_by("pain", biggest_first)', e))
    for s in SUMMARIES for e in ENGINES])
def test_gather_columns_by_their_start_then_group_summary_then_sort(summary, engine):
    word, how = SUMMARIES[summary]
    got = getattr(start("clinic", engine).gather_into_rows(starts_with="pain_week_", names_to="week",
                                                           values_to="pain"), word)(
        "pain", for_each_group_in=["ward", "week"]).sort_by("pain", biggest_first=True)
    df = example("clinic")
    weeks = [c for c in df.columns if c.startswith("pain_week_")]
    long = df.melt(id_vars=[c for c in df.columns if c not in weeks], value_vars=weeks, var_name="week",
                   value_name="pain")
    want = pandas_summary(long, ["ward", "week"], "pain", how).sort_values("pain", ascending=False, kind="stable")
    same_summary(got, want, ["ward", "week"], "pain")


SPREADS = {"fruit": ("shop", "fruit", "count"), "weather": ("month", "city", "temperature")}


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f"{SUMMARIES[s][0]}(per {SPREADS[n][0]} and {SPREADS[n][1]})",
                                      f'spread_into_columns(names_from="{SPREADS[n][1]}", '
                                      f'values_from="{SPREADS[n][2]}")', e))
    for n in SPREADS for s in SUMMARIES for e in ENGINES])
def test_group_summary_then_spread_into_columns(name, summary, engine):
    rows, names, value = SPREADS[name]
    word, how = SUMMARIES[summary]
    got = frame(getattr(start(name, engine), word)(value, for_each_group_in=[rows, names])
                .spread_into_columns(names_from=names, values_from=value))
    want = pandas_summary(example(name), [rows, names], value, how).pivot(index=rows, columns=names, values=value)
    assert got.columns[0] == rows and sorted(got.columns[1:]) == sorted(want.columns)
    got = got.set_index(rows).sort_index()
    for column in want.columns:
        assert got[column].astype(float).tolist() == pytest.approx(want[column].astype(float).tolist(), nan_ok=True)


# ================================================================ 7. two tables: join / add rows -> group -> summarise or test
def _teachers(engine):
    data = {"class": ["A", "B", "C"], "teacher": ["Ms Olsen", "Mr Haugen", "Ms Olsen"]}
    return start(pd.DataFrame(data), engine), pd.DataFrame(data)


@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("marks", 'join_with(teachers, using="class")', f'{SUMMARIES[s][0]}'
                                   '("marks", per teacher)', 'sort_by("marks", biggest_first)', e))
    for s in SUMMARIES for e in ENGINES])
def test_join_two_tables_then_group_summary(summary, engine):
    word, how = SUMMARIES[summary]
    teachers, teachers_df = _teachers(engine)
    got = getattr(start("marks", engine).join_with(teachers, using="class"), word)(
        "marks", for_each_group_in="teacher").sort_by("marks", biggest_first=True)
    joined = example("marks").merge(teachers_df, on="class")
    want = pandas_summary(joined, "teacher", "marks", how).sort_values("marks", ascending=False, kind="stable")
    same_summary(got, want, ["teacher"], "marks")


@pytest.mark.parametrize("engine", ENGINES)
def test_join_two_tables_then_filter_then_test(engine):
    from scipy import stats

    teachers, teachers_df = _teachers(engine)
    result = start("marks", engine).join_with(teachers, using="class").keep_rows_where("subject", is_equal_to="Maths") \
        .compare_averages_of("marks", for_each_group_in="teacher")
    df = example("marks").merge(teachers_df, on="class").query("subject == 'Maths'")
    want = stats.ttest_ind(df.loc[df["teacher"] == "Mr Haugen", "marks"], df.loc[df["teacher"] == "Ms Olsen", "marks"],
                           equal_var=False)
    assert result.get_column("p-value").as_numpy().tolist() == pytest.approx([want.pvalue])


@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("school", 'join_with(regions, using="school", keep="all rows from this table")',
                                   'keep_rows_where("region", is_equal_to="north")',
                                   f'{SUMMARIES[s][0]}("marks", per class)', e))
    for s in SUMMARIES for e in ENGINES])
def test_left_join_then_filter_on_the_joined_column_then_group_summary(summary, engine):
    word, how = SUMMARIES[summary]
    schools = sorted(example("school")["school"].unique())
    regions = pd.DataFrame({"school": schools[:-1], "region": ["north", "south"] * (len(schools) // 2 - 1) + ["north"]})
    got = getattr(start("school", engine).join_with(start(regions, engine), using="school",
                                                    keep="all rows from this table")
                  .keep_rows_where("region", is_equal_to="north"), word)("marks", for_each_group_in="class")
    df = example("school").merge(regions, on="school", how="left")
    same_summary(got, pandas_summary(df[df["region"] == "north"], "class", "marks", how), ["class"], "marks")


@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("marks", 'add_column("term", value="spring")', "add_rows_from(autumn marks)",
                                   f'{SUMMARIES[s][0]}("marks", per term and class)', e))
    for s in SUMMARIES for e in ENGINES])
def test_add_the_rows_of_another_table_then_group_summary(summary, engine):
    word, how = SUMMARIES[summary]
    autumn = example("marks").assign(marks=lambda d: d["marks"] - 5, term="autumn")
    got = getattr(start("marks", engine).add_column("term", value="spring").add_rows_from(start(autumn, engine)),
                  word)("marks", for_each_group_in=["term", "class"])
    both = pd.concat([example("marks").assign(term="spring"), autumn], ignore_index=True)
    same_summary(got, pandas_summary(both, ["term", "class"], "marks", how), ["term", "class"], "marks")


# ================================================================ 8. show_first_rows(n) / show_last_rows(n) -> next word (D8)
SHOWN = {"marks": ("class", "marks", 20), "school": ("class", "sleep", 40), "weather": ("city", "rain", 15)}


@pytest.mark.parametrize("name, which, summary, engine", [
    pytest.param(n, w, s, e, id=chain_id(n, f"{w}({SHOWN[n][2]})", f"{SUMMARIES[s][0]}(per {SHOWN[n][0]})", e))
    for n in SHOWN for w in ("show_first_rows", "show_last_rows") for s in SUMMARIES for e in ENGINES])
def test_show_rows_then_group_summary(name, which, summary, engine):
    group, value, n = SHOWN[name]
    word, how = SUMMARIES[summary]
    table = start(name, engine)
    got = getattr(getattr(table, which)(n), word)(value, for_each_group_in=group)
    df = example(name)
    shown = df.head(n) if which == "show_first_rows" else df.tail(n)
    same_summary(got, pandas_summary(shown, group, value, how), [group], value)
    assert len(table) == len(df)  # the table itself is not changed


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f"show_first_rows({SHOWN[n][2]})", f'sort_by("{SHOWN[n][1]}", biggest_first)',
                                   "keep_first_rows(3)", e))
    for n in SHOWN for e in ENGINES])
def test_show_first_rows_then_sort_then_top_rows(name, engine):
    _, value, n = SHOWN[name]
    got = start(name, engine).show_first_rows(n).sort_by(value, biggest_first=True).keep_first_rows(3)
    want = example(name).head(n).sort_values(value, ascending=False, kind="stable").head(3)
    same_frame(got, want)


# ================================================================ 9. top rows per group, count each, several measures
TOP_PER_GROUP = {"marks": ("class", "marks"), "school": ("school", "marks"), "weather": ("city", "rain")}


@pytest.mark.parametrize("name, word, engine", [
    pytest.param(n, w, e, id=chain_id(n, f'{w}(2, by="{TOP_PER_GROUP[n][1]}", for_each_group_in="{TOP_PER_GROUP[n][0]}")',
                                      e))
    for n in TOP_PER_GROUP for w in ("keep_biggest_rows", "keep_smallest_rows") for e in ENGINES])
def test_top_rows_in_each_group(name, word, engine):
    group, value = TOP_PER_GROUP[name]
    got = frame(getattr(start(name, engine), word)(2, by=value, for_each_group_in=group))
    df = example(name)
    pick = "nlargest" if word == "keep_biggest_rows" else "nsmallest"
    want = df.groupby(group, group_keys=False)[value].apply(lambda s: getattr(s, pick)(2))
    assert list(got.columns) == list(df.columns)
    assert sorted(zip(got[group], got[value])) == sorted(zip(df.loc[want.index, group], want))


COUNT_EACH = {"school": "class", "clinic": "age_group", "fruit": "fruit", "marks": "subject"}


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'count_each("{COUNT_EACH[n]}")', 'sort_by("count", biggest_first)',
                                   "keep_first_rows(3)", e))
    for n in COUNT_EACH for e in ENGINES])
def test_count_each_then_sort_then_top_rows(name, engine):
    column = COUNT_EACH[name]
    got = frame(start(name, engine).count_each(column, in_percent=True)  # owner, 2026-12-02, rank 11
                .sort_by("count", biggest_first=True).keep_first_rows(3))
    counts = example(name)[column].value_counts()
    assert list(got.columns) == [column, "count", "percent"]
    assert got["count"].tolist() == counts.head(3).tolist()
    assert dict(zip(got[column], got["count"])) == {k: counts[k] for k in got[column]}
    assert got["percent"].tolist() == pytest.approx((100 * got["count"] / counts.sum()).round(1).tolist())


ALL_MEASURES = {"average": "mean", "total": "sum", "median": "median", "biggest": "max", "smallest": "min",
                "standard deviation": "std", "count": "count"}


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'find_summary_of("{TABLES[n]["value"]}", show=[all measures], '
                                      f'for_each_group_in="{TABLES[n]["group"]}")', 'sort_by("average", biggest_first)',
                                   f"keep_first_rows({TABLES[n]['top']})", e))
    for n in TABLES for e in ENGINES])
def test_several_measures_per_group_then_sort_then_top_rows(name, engine):
    spec = TABLES[name]
    group, value, top = spec["group"], spec["value"], spec["top"]
    got = frame(start(name, engine).find_summary_of(value, show=list(ALL_MEASURES), for_each_group_in=group)
                .sort_by("average", biggest_first=True).keep_first_rows(top))
    want = example(name).groupby(group)[value].agg(list(ALL_MEASURES.values()))
    want.columns = list(ALL_MEASURES)
    want = want.reset_index().sort_values("average", ascending=False, kind="stable").head(top)
    assert list(got.columns) == [group, "column", *ALL_MEASURES]  # group first (owner, 2026-12-02, rank 7)
    assert set(got["column"]) == {value}
    same_frame(got.drop(columns="column"), want)


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'count_different_values_in(per {TABLES[n]["group"]})',
                                   f'sort_by("{ {"marks": "name", "school": "pupil"}[n]}", biggest_first)', e))
    for n in ("marks", "school") for e in ENGINES])
def test_count_different_values_per_group_then_sort(name, engine):
    group = TABLES[name]["group"]
    column = {"marks": "name", "school": "pupil"}[name]
    got = start(name, engine).count_different_values_in(column, for_each_group_in=group) \
        .sort_by(column, biggest_first=True)  # owner, 2026-12-02, rank 34: the count keeps the column's name
    want = example(name).groupby(group)[column].nunique().reset_index() \
        .sort_values(column, ascending=False, kind="stable")
    same_summary(got, want, [group], column)


# ================================================================ 10. a part of a date -> group -> summarise
# weekday and month names keep calendar order (owner, 2026-12-03): the pandas reference is the ordered Categorical
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DATE_PARTS = {"year": lambda s: s.dt.year,
              "month name": lambda s: pd.Categorical(s.dt.month_name(), categories=MONTH_NAMES, ordered=True),
              "quarter": lambda s: s.dt.quarter,
              "weekday name": lambda s: pd.Categorical(s.dt.day_name(), categories=WEEKDAY_NAMES, ordered=True)}


@pytest.mark.parametrize("part, summary, engine", [
    pytest.param(p, s, e, id=chain_id("river", f'add_column_with_part_of_date("when", part="{p}")',
                                      f'{SUMMARIES[s][0]}("nitrate", per station and when)', e))
    for p in DATE_PARTS for s in SUMMARIES for e in ENGINES])
def test_part_of_a_date_then_group_summary(part, summary, engine):
    word, how = SUMMARIES[summary]
    got = getattr(start("river", engine).add_column_with_part_of_date("when", from_column="date", part=part),
                  word)("nitrate", for_each_group_in=["station", "when"])
    df = example("river")
    df["when"] = DATE_PARTS[part](df["date"])
    same_summary(got, pandas_summary(df, ["station", "when"], "nitrate", how), ["station", "when"], "nitrate")


# ================================================================ the fast engine really is Polars
def test_the_fast_tables_of_this_file_are_polars_tables():
    assert start("marks", "fast")._frame.implementation.is_polars()
    assert not start("marks", "normal")._frame.implementation.is_polars()


# ================================================================ 11. a running or rolling value within groups -> summarise
WINDOWS = {"growth": ("country", "population", "year"), "visitors": ("museum", "visitors", "month")}
ROLLING_SHOWS = {"average": "mean", "total": "sum", "median": "median", "biggest": "max", "smallest": "min",
                 "standard deviation": "std"}


@pytest.mark.parametrize("name, show, engine", [
    pytest.param(n, s, e, id=chain_id(n, f'add_rolling_column("rolling", from_column="{WINDOWS[n][1]}", window=3, '
                                         f'show="{s}", for_each_group_in="{WINDOWS[n][0]}", sorted_by="{WINDOWS[n][2]}")',
                                      f'find_biggest_of("rolling", per {WINDOWS[n][0]})', e))
    for n in WINDOWS for s in ROLLING_SHOWS for e in ENGINES])
def test_rolling_value_within_groups_then_group_summary(name, show, engine):
    group, value, order = WINDOWS[name]
    table = start(name, engine).add_rolling_column("rolling", from_column=value, window=3, show=show,
                                                   for_each_group_in=group, sorted_by=order)
    df = example(name).sort_values(order, kind="stable")
    df["rolling"] = getattr(df.groupby(group)[value].rolling(3), ROLLING_SHOWS[show])().reset_index(level=0, drop=True)
    df = df.sort_index()
    assert frame(table)["rolling"].tolist() == pytest.approx(df["rolling"].tolist(), nan_ok=True)
    got = table.find_biggest_of("rolling", for_each_group_in=group)
    same_summary(got, pandas_summary(df, group, "rolling", "max"), [group], "rolling")


@pytest.mark.parametrize("name, in_percent, summary, engine", [
    pytest.param(n, p, s, e, id=chain_id(n, f'add_change_column("change", from_column="{WINDOWS[n][1]}", '
                                            f'in_percent={p}, for_each_group_in="{WINDOWS[n][0]}", '
                                            f'sorted_by="{WINDOWS[n][2]}")', f'{SUMMARIES[s][0]}("change", per '
                                            f'{WINDOWS[n][0]})', e))
    for n in WINDOWS for p in (False, True) for s in ("average", "biggest", "standard deviation") for e in ENGINES])
def test_change_from_the_row_before_within_groups_then_group_summary(name, in_percent, summary, engine):
    group, value, order = WINDOWS[name]
    word, how = SUMMARIES[summary]
    got = getattr(start(name, engine).add_change_column("change", from_column=value, in_percent=in_percent,
                                                        for_each_group_in=group, sorted_by=order),
                  word)("change", for_each_group_in=group)
    df = example(name).sort_values(order, kind="stable")
    change = df.groupby(group)[value].pct_change() * 100 if in_percent else df.groupby(group)[value].diff()
    df["change"] = change
    same_summary(got, pandas_summary(df, group, "change", how), [group], "change")


# ================================================================ 12. group -> summarise -> keep the groups that pass -> sort
HAVING = {"marks": (["class", "subject"], "marks"), "school": (["school"], "sleep"),
          "weather": (["city", "month"], "rain")}


@pytest.mark.parametrize("name, summary, engine", [
    pytest.param(n, s, e, id=chain_id(n, f"{SUMMARIES[s][0]}(per {' and '.join(HAVING[n][0])})",
                                      f'keep_rows_where("{HAVING[n][1]}", is_above=the middle value)',
                                      f'sort_by("{HAVING[n][1]}")', e))
    for n in HAVING for s in SUMMARIES for e in ENGINES])
def test_group_summary_then_keep_the_groups_above_a_value_then_sort(name, summary, engine):
    keys, value = HAVING[name]
    word, how = SUMMARIES[summary]
    want = pandas_summary(example(name), keys, value, how)
    cut = float(want[value].median())
    got = getattr(start(name, engine), word)(value, for_each_group_in=keys).keep_rows_where(value, is_above=cut) \
        .sort_by(value)
    same_summary(got, want[want[value] > cut].sort_values(value, kind="stable"), keys, value)


# ================================================================ 13. count per two groups -> share within each group
SHARES = {"school": ("class", "breakfast"), "clinic": ("ward", "age_group"), "fruit": ("shop", "fruit")}


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f"count_rows(for_each_group_in=[{SHARES[n][0]}, {SHARES[n][1]}])",
                                   f'add_column("share", "count / total(count)", for_each_group_in="{SHARES[n][0]}")',
                                   'sort_by("share", biggest_first)', e))
    for n in SHARES for e in ENGINES])
def test_count_per_two_groups_then_share_within_each_group(name, engine):
    outer, inner = SHARES[name]
    got = start(name, engine).count_rows(for_each_group_in=[outer, inner]) \
        .add_column("share", "count / total(count)", for_each_group_in=outer).sort_by("share", biggest_first=True)
    want = example(name).groupby([outer, inner]).size().rename("count").reset_index()
    want["share"] = want["count"] / want.groupby(outer)["count"].transform("sum")
    want = want.sort_values("share", ascending=False, kind="stable")
    got = frame(got)
    assert list(got.columns) == [outer, inner, "count", "share"]
    assert got["share"].tolist() == pytest.approx(want["share"].tolist())
    as_dict = lambda f: {(a, b): (c, round(s, 9)) for a, b, c, s in zip(f[outer], f[inner], f["count"], f["share"])}
    assert as_dict(got) == as_dict(want)


# ================================================================ 14. sort -> the first rows of each group
@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'sort_by("{TOP_PER_GROUP[n][1]}", biggest_first)',
                                   f'keep_first_rows(2, for_each_group_in="{TOP_PER_GROUP[n][0]}")', e))
    for n in TOP_PER_GROUP for e in ENGINES])
def test_sort_then_first_rows_of_each_group(name, engine):
    group, value = TOP_PER_GROUP[name]
    got = start(name, engine).sort_by(value, biggest_first=True).keep_first_rows(2, for_each_group_in=group)
    df = example(name).sort_values(value, ascending=False, kind="stable")
    want = df.groupby(group).head(2)
    got = frame(got)
    assert list(got.columns) == list(want.columns)
    assert got[value].tolist() == want[value].tolist()
    assert sorted(zip(got[group], got[value])) == sorted(zip(want[group], want[value]))


# ================================================================ 15. group -> summarise -> line chart with a colour per group
@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("school", f'{SUMMARIES[s][0]}("marks", per days_absent and class)',
                                   'draw_lines(x="days_absent", y="marks", colour="class")', "label_y",
                                   "save", e))
    for s in SUMMARIES for e in ENGINES])
def test_group_summary_then_lines_with_a_colour_per_group(summary, engine, tmp_path):
    import matplotlib.pyplot as plt

    word, how = SUMMARIES[summary]
    chart = getattr(start("school", engine), word)("marks", for_each_group_in=["days_absent", "class"]) \
        .start_chart().draw_lines(x="days_absent", y="marks", colour="class").label_y("Marks")
    chart.save(tmp_path / "lines.png")
    # a group of one pupil has no standard deviation: seaborn lineplot leaves such empty points out of the line
    want = pandas_summary(example("school"), ["class", "days_absent"], "marks", how).dropna(subset=["marks"])
    fig = chart.as_matplotlib()
    try:
        ax = fig.axes[0]
        # as seaborn draws them: the lines with data, and a legend entry of the same colour naming each one
        colour_of = {line.get_label(): line.get_color() for line in ax.lines if not line.get_label().startswith("_")}
        drawn = {line.get_color(): (list(line.get_xdata()), list(line.get_ydata())) for line in ax.lines
                 if len(line.get_xdata())}
        lines = {label: drawn[colour] for label, colour in colour_of.items()}
        assert ax.get_ylabel() == "Marks"
    finally:
        plt.close(fig)
    assert sorted(lines) == sorted(want["class"].unique())
    for group, (x, y) in lines.items():
        rows = want[want["class"] == group].sort_values("days_absent")
        assert [float(v) for v in x] == rows["days_absent"].astype(float).tolist()
        assert [float(v) for v in y] == pytest.approx(rows["marks"].tolist(), nan_ok=True)


# ================================================================ 16. a table on one engine joined with a table on the other
@pytest.mark.parametrize("engine, other_engine", [
    pytest.param("normal", "fast", id="normal table -> join_with(fast table) -> find_average_of(per teacher)"),
    pytest.param("fast", "normal", id="fast table -> join_with(normal table) -> find_average_of(per teacher)")])
def test_join_tables_of_the_two_engines_then_group_summary(engine, other_engine):
    teachers, teachers_df = _teachers(other_engine)
    got = start("marks", engine).join_with(teachers, using="class").find_average_of("marks", for_each_group_in="teacher")
    want = pandas_summary(example("marks").merge(teachers_df, on="class"), "teacher", "marks", "mean")
    same_summary(got, want, ["teacher"], "marks")


# ================================================================ 17. dates: a summary for each month, and a filter on months
@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("shop", f'{SUMMARIES[s][0]}("sales", for_each_group_in=["shop", "date"], '
                                           'every="month")', 'sort_by("sales", biggest_first)', e))
    for s in SUMMARIES for e in ENGINES])
def test_summary_for_each_month_then_sort(summary, engine):
    word, how = SUMMARIES[summary]
    got = frame(getattr(start("shop", engine), word)("sales", for_each_group_in=["shop", "date"], every="month")
                .sort_by("sales", biggest_first=True))
    df = example("shop")
    want = getattr(df.groupby(["shop", pd.Grouper(key="date", freq="MS")])["sales"], how)().reset_index() \
        .sort_values("sales", ascending=False, kind="stable")
    assert list(got.columns) == ["shop", "date", "sales"]
    assert got["sales"].tolist() == pytest.approx(want["sales"].tolist())
    month = lambda f: {(s, pd.Timestamp(d).strftime("%Y-%m")): v for s, d, v in zip(f["shop"], f["date"], f["sales"])}
    assert month(got) == pytest.approx(month(want))


@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("shop", 'keep_rows_where("date", is_between=["2026-01", "2026-02"])',
                                   f'{SUMMARIES[s][0]}("sales", per shop)', e))
    for s in SUMMARIES for e in ENGINES])
def test_filter_whole_months_then_group_summary(summary, engine):
    word, how = SUMMARIES[summary]
    got = getattr(start("shop", engine).keep_rows_where("date", is_between=["2026-01", "2026-02"]), word)(
        "sales", for_each_group_in="shop")
    df = example("shop")
    df = df[(df["date"] >= "2026-01-01") & (df["date"] < "2026-03-01")]  # both months whole
    same_summary(got, pandas_summary(df, "shop", "sales", how), ["shop"], "sales")


# ================================================================ 18. new columns within groups, groups from numbers, filling
@pytest.mark.parametrize("summary, engine", [
    pytest.param(s, e, id=chain_id("marks", 'add_group_column("grade", from_column="marks", cut_at=[60, 80])',
                                   "count_rows(per grade)" if s == "count" else
                                   f'{SUMMARIES[s][0]}("hours", per grade)', e))
    for s in [*SUMMARIES, "count"] for e in ENGINES])
def test_groups_from_numbers_then_group_summary(summary, engine):
    table = start("marks", engine).add_group_column("grade", from_column="marks", cut_at=[60, 80],
                                                    names=["low", "middle", "high"])
    df = example("marks")
    # a value on a cut goes into the higher group (pandas cut(right=False))
    df["grade"] = pd.cut(df["marks"], [-np.inf, 60, 80, np.inf], right=False, labels=["low", "middle", "high"]) \
        .astype(str)
    if summary == "count":
        got, value, how = table.count_rows(for_each_group_in="grade"), "count", "count"
    else:
        (word, how), value = SUMMARIES[summary], "hours"
        got = getattr(table, word)("hours", for_each_group_in="grade")
    same_summary(got, pandas_summary(df, "grade", value, how), ["grade"], value)


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'add_rank_column("place", from_column="{TOP_PER_GROUP[n][1]}", '
                                      f'for_each_group_in="{TOP_PER_GROUP[n][0]}")',
                                   'keep_rows_where("place", is_at_most=2)', e))
    for n in TOP_PER_GROUP for e in ENGINES])
def test_rank_within_groups_then_keep_the_best_places(name, engine):
    group, value = TOP_PER_GROUP[name]
    got = start(name, engine).add_rank_column("place", from_column=value, for_each_group_in=group) \
        .keep_rows_where("place", is_at_most=2)
    df = example(name)
    df["place"] = df.groupby(group)[value].rank(method="min", ascending=False)
    same_frame(got, df[df["place"] <= 2])


@pytest.mark.parametrize("name, engine", [
    pytest.param(n, e, id=chain_id(n, f'add_z_score_column("z", from_column="{TOP_PER_GROUP[n][1]}", '
                                      f'for_each_group_in="{TOP_PER_GROUP[n][0]}")', 'keep_rows_where("z", is_above=1)',
                                   f'count_rows(per {TOP_PER_GROUP[n][0]})', e))
    for n in TOP_PER_GROUP for e in ENGINES])
def test_z_scores_within_groups_then_filter_then_count(name, engine):
    group, value = TOP_PER_GROUP[name]
    table = start(name, engine).add_z_score_column("z", from_column=value, for_each_group_in=group)
    df = example(name)
    df["z"] = df.groupby(group)[value].transform(lambda s: (s - s.mean()) / s.std())
    assert frame(table)["z"].tolist() == pytest.approx(df["z"].tolist(), nan_ok=True)
    got = table.keep_rows_where("z", is_above=1).count_rows(for_each_group_in=group)
    same_summary(got, pandas_summary(df[df["z"] > 1], group, "count", "count"), [group], "count")


@pytest.mark.parametrize("engine", ENGINES)
def test_summary_of_several_columns_with_several_measures(engine):
    got = frame(start("school", engine).find_summary_of(["hours", "sleep"], show=["average", "count"],
                                                        for_each_group_in="class"))
    long = example("school").melt(id_vars=["class"], value_vars=["hours", "sleep"], var_name="column")
    # rows group first, then column (owner, 2026-12-02); "hours" and "sleep" sort as they are given
    want = long.groupby(["class", "column"])["value"].agg(["mean", "count"]).reset_index() \
        .rename(columns={"mean": "average"})
    want = want[["class", "column", "average", "count"]]  # group first (owner, 2026-12-02, rank 7)
    same_frame(got, want)


@pytest.mark.parametrize("with_the, summary, engine", [
    pytest.param(w, s, e, id=chain_id("school", f'fill_empty_cells_in("sleep", with_the="{w}")',
                                      f'{SUMMARIES[s][0]}("sleep", per school)', e))
    for w in ("average", "median") for s in ("average", "standard deviation", "smallest") for e in ENGINES])
def test_fill_empty_cells_then_group_summary(with_the, summary, engine):
    word, how = SUMMARIES[summary]
    got = getattr(start("school", engine).fill_empty_cells_in("sleep", with_the=with_the), word)(
        "sleep", for_each_group_in="school")
    df = example("school")
    df["sleep"] = df["sleep"].fillna(df["sleep"].mean() if with_the == "average" else df["sleep"].median())
    same_summary(got, pandas_summary(df, "school", "sleep", how), ["school"], "sleep")
