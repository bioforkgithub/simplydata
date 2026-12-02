"""explain() gives one row per term again, and show="how well it fits" gives the fit measures as their own table.

Owner's decision of 2026-12-01 (reverses D2a of 2026-11-30, which appended the fit measures as rows under the terms).
In chains those rows mixed with the effects: keep_rows_where("term", ...).sort_by("p-value") gave 8 rows instead of
2, with "model as a whole" sorted in among the effects, and a logistic model's "residual deviance" sat in the column
"odds ratio". statsmodels keeps res.params apart from res.rsquared / res.aic, and R broom keeps tidy() apart from
glance(): explain() is the tidy() table, show="how well it fits" the glance() table. Every number is checked against
statsmodels. Each test here fails on 2ff2ab1, except the check that show= still takes one value at a time.
"""

from __future__ import annotations

import numpy as np
import pytest

import simplydata as sdata
from simplydata import SimplydataError

ENGINES = ["normal", "fast"]


@pytest.fixture(autouse=True)
def no_browser(monkeypatch):
    """No test may open a browser or a window."""
    import webbrowser

    monkeypatch.setattr(webbrowser, "open", lambda *a, **k: pytest.fail("a browser was opened"))
    monkeypatch.setattr(webbrowser, "open_new_tab", lambda *a, **k: pytest.fail("a browser was opened"))


def _frame(name):
    return sdata.get_example(name).as_pandas()


def _start(df, engine):
    return sdata.table(df.copy(), fast=engine == "fast")


def _yes(df, column):
    return df.assign(**{column: (df[column] == "yes").astype(int)})


def _in_our_order(values, ours):
    """statsmodels' values (it lists group columns first) in the order of simplydata's terms."""
    names = {"(intercept)": "Intercept", "breakfast (yes)": "breakfast[T.yes]",
             "treatment (usual care)": "treatment[T.usual care]"}
    return [values[names.get(term, term)] for term in ours]


# ---------------------------------------------------------------- one row per term, as statsmodels params
@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("kind", ["least squares", "logistic", "poisson"])
def test_explain_has_exactly_one_row_per_term_like_statsmodels_params(kind, engine, capsys):
    import statsmodels.formula.api as smf

    df = _frame("school")
    if kind == "least squares":
        result = _start(df, engine).explain("marks", using=["hours", "breakfast"])
        fit, effect = smf.ols("marks ~ hours + breakfast", df).fit(), "estimate"
        want = fit.params
    elif kind == "logistic":
        result = _start(df, engine).explain("passed", using=["hours", "breakfast"], outcome="yes or no")
        fit, effect = smf.logit("passed ~ hours + breakfast", _yes(df, "passed")).fit(disp=0), "odds ratio"
        want = np.exp(fit.params)
    else:
        result = _start(df, engine).explain("days_absent", using=["hours", "breakfast"], outcome="counts")
        fit, effect = smf.poisson("days_absent ~ hours + breakfast", df).fit(disp=0), "rate ratio"
        want = np.exp(fit.params)
    assert result.get_column("term") == ["(intercept)", "hours", "breakfast (yes)"]
    assert len(result.get_column("term")) == len(fit.params)
    terms = result.get_column("term")
    assert list(result.get_column(effect)) == pytest.approx(_in_our_order(want, terms), rel=1e-6)
    assert list(result.get_column("p-value")) == pytest.approx(_in_our_order(fit.pvalues, terms), rel=1e-5)
    out = capsys.readouterr().out
    assert "AIC" in out  # the printout still says how well it fits


# ---------------------------------------------------------------- the two chains of the chains PDF
@pytest.mark.parametrize("engine", ENGINES)
def test_school_chain_keeps_the_two_terms_in_statsmodels_p_value_order(engine):
    import statsmodels.formula.api as smf

    df = _frame("school")
    got = _start(df, engine).explain("marks", using=["hours", "breakfast"]) \
        .keep_rows_where("term", is_not_equal_to="(intercept)").sort_by("p-value")
    fit = smf.ols("marks ~ hours + breakfast", df).fit()
    order = fit.pvalues.drop("Intercept").sort_values(kind="stable")
    names = {"hours": "hours", "breakfast[T.yes]": "breakfast (yes)"}
    assert got.get_column("term") == [names[k] for k in order.index]
    assert list(got.get_column("p-value")) == pytest.approx(list(order), rel=1e-6)


@pytest.mark.parametrize("engine", ENGINES)
def test_trial_chain_gives_three_odds_ratios_equal_to_exp_of_statsmodels_params(engine):
    import statsmodels.formula.api as smf

    df = _frame("trial")
    got = _start(df, engine).keep_rows_where("age", is_at_least=60) \
        .explain("died", using=["age", "treatment"], outcome="yes or no").keep_columns("term", "odds ratio")
    older = _yes(df[df["age"] >= 60], "died")
    fit = smf.logit("died ~ age + treatment", older).fit(disp=0)
    assert got.get_column("term") == ["(intercept)", "age", "treatment (usual care)"]
    want = _in_our_order(np.exp(fit.params), got.get_column("term"))
    assert list(got.get_column("odds ratio")) == pytest.approx(want, rel=1e-6)


# ---------------------------------------------------------------- show="how well it fits", as statsmodels
@pytest.mark.parametrize("engine", ENGINES)
def test_how_well_it_fits_gives_the_least_squares_measures_of_statsmodels(engine):
    import statsmodels.formula.api as smf

    df = _frame("school")
    fit_table = _start(df, engine).explain("marks", using=["hours", "breakfast"], show="how well it fits")
    fit = smf.ols("marks ~ hours + breakfast", df).fit()
    assert fit_table.get_column("measure") == ["R squared", "adjusted R squared", "model as a whole", "AIC", "BIC",
                                               "rows"]
    assert fit_table.get_cell_at("R squared", "value") == pytest.approx(fit.rsquared, rel=1e-10)
    assert fit_table.get_cell_at("adjusted R squared", "value") == pytest.approx(fit.rsquared_adj, rel=1e-10)
    assert fit_table.get_cell_at("model as a whole", "statistic name") == "F"
    assert fit_table.get_cell_at("model as a whole", "statistic") == pytest.approx(fit.fvalue, rel=1e-9)
    assert fit_table.get_cell_at("model as a whole", "degrees of freedom") == fit.df_model
    assert fit_table.get_cell_at("model as a whole", "p-value") == pytest.approx(fit.f_pvalue, rel=1e-6)
    # AIC and BIC as R AIC() and BIC(), which count the standard deviation too: statsmodels' + 2 and + log(n)
    assert fit_table.get_cell_at("AIC", "value") == pytest.approx(fit.aic + 2, rel=1e-9)
    assert fit_table.get_cell_at("BIC", "value") == pytest.approx(fit.bic + np.log(fit.nobs), rel=1e-9)
    assert fit_table.get_cell_at("rows", "value") == fit.nobs


@pytest.mark.parametrize("engine", ENGINES)
def test_how_well_it_fits_gives_the_logistic_measures_of_statsmodels(engine):
    import statsmodels.formula.api as smf

    df = _frame("school")
    fit_table = _start(df, engine).explain("passed", using=["hours", "breakfast"], outcome="yes or no",
                                           show="how well it fits")
    fit = smf.logit("passed ~ hours + breakfast", _yes(df, "passed")).fit(disp=0)
    assert fit_table.get_column("measure") == ["residual deviance", "deviance with no columns", "model as a whole",
                                               "pseudo R squared", "AIC", "BIC", "rows"]
    assert fit_table.get_cell_at("pseudo R squared", "value") == pytest.approx(fit.prsquared, rel=1e-6)
    assert fit_table.get_cell_at("model as a whole", "p-value") == pytest.approx(fit.llr_pvalue, rel=1e-5)
    assert fit_table.get_cell_at("model as a whole", "statistic") == pytest.approx(fit.llr, rel=1e-6)
    assert fit_table.get_cell_at("AIC", "value") == pytest.approx(fit.aic, rel=1e-6)
    assert fit_table.get_cell_at("BIC", "value") == pytest.approx(fit.bic, rel=1e-6)
    assert fit_table.get_cell_at("residual deviance", "value") == pytest.approx(-2 * fit.llf, rel=1e-6)


def test_how_well_it_fits_keeps_the_explain_printout(capsys):
    sdata.get_example("school").explain("marks", using=["hours"], show="how well it fits")
    out = capsys.readouterr().out
    assert "hours" in out and "AIC" in out


def test_a_model_without_fit_measures_says_so(monkeypatch):
    from simplydata.table import models

    school = sdata.get_example("school")
    original = models.ModelWords._term_table

    def without_measures(self, model, *args, **kwargs):  # a model kind whose printout names no fit measure
        model["fit_rows"] = []
        return original(self, model, *args, **kwargs)

    monkeypatch.setattr(models.ModelWords, "_term_table", without_measures)
    with pytest.raises(SimplydataError, match="gives no fit measures"):
        school.explain("marks", using=["hours"], show="how well it fits")


def test_show_takes_one_value_so_fit_measures_do_not_combine():
    with pytest.raises(SimplydataError, match="one choice at a time"):
        sdata.get_example("school").explain("passed", using=["hours"], outcome="yes or no",
                                            show=["odds ratios", "how well it fits"])


# ---------------------------------------------------------------- did you mean, pointers
@pytest.mark.parametrize("other", ["goodness of fit", "glance", "fit", "fit measures", "model fit", "fit statistics",
                                   "Goodness-of-fit"])
def test_other_names_of_the_fit_table_say_did_you_mean(other):
    with pytest.raises(SimplydataError, match='Did you mean show="how well it fits"'):
        sdata.get_example("school").explain("marks", using=["hours"], show=other)


def test_a_fit_measure_asked_of_the_effects_table_points_to_the_fit_table(capsys):
    result = sdata.get_example("school").explain("marks", using=["hours"])
    with pytest.raises(SimplydataError) as info:
        result.get_cell_at("R squared", "estimate")
    assert 'table.explain(..., show="how well it fits").get_cell_at("R squared", "value")' in str(info.value)


def test_res_rsquared_points_to_how_well_it_fits_with_code_to_copy(capsys):
    result = sdata.get_example("school").explain("marks", using=["hours", "breakfast"])
    for habit in ("rsquared", "aic"):
        with pytest.raises(Exception) as info:
            getattr(result, habit)
        said = str(info.value)
        assert 'show="how well it fits"' in said, said
        assert 'table = sdata.get_example("school")' in said and 'fit.get_cell_at("R squared", "value")' in said
