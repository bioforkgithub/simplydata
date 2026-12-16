"""Regression tests for chapter 12 of the statistics book (repeated measures and mixed models).

P1  explain(grouped_by=) fitted in R lme4 (own_slope_for=, p_value_by="satterthwaite", crossed_with=, and the yes/no
    and count outcomes) read every message of lme4's optinfo as "the fit did not settle fully". lme4 also puts its
    "boundary (singular) fit" message there, so a singular fit printed a false convergence note, and for the
    linear models the note named statsmodels, which did not fit the model. A singular fit now gets only its own
    note; a real convergence message names R lme4.
P2  explain(outcome="ordered groups", grouped_by=, effects="for the whole population") (statsmodels OrdinalGEE with a
    global odds ratio) dropped statsmodels' warning that the working covariance of a group was not positive
    semi-definite and had to be projected. With the course_feedback data (3 groups of 33 to 50 rows) every step
    warned, and the odds ratios came out far from those of within_groups="independent" (0.0869 against 0.765) with no
    note. The printout now says so and points to within_groups="independent".
P3  explain(grouped_by=["school", "class"]) (statsmodels MixedLM with a variance component for the classes) stopped
    Powell's search short of the REML optimum, so the effect of hours differed from lme4's. A finer BFGS step from
    Powell's answer is now kept when it converges to a likelihood at least as high.
P4  (review of P3) the BFGS step ran inside the warnings block of the first fit, so when it did not reach its
    tolerance its ConvergenceWarnings set "trouble" although its answer was thrown away: explain(grouped_by=[a, b])
    printed a false "did not settle" note next to Powell's numbers (R lme4 gives no message on the same data).
P5  (review of P1) the filter grepl('singular', ...) also hid lme4's real failure "Hessian is numerically singular:
    parameters are not uniquely determined". Only lme4's own "boundary (singular) fit" message is now left out.
P6  explain(effects="for the whole population") for numbers, yes or no and counts (statsmodels GEE) dropped the same
    "not PSD, projected" warning that P2 reports for ordinal GEE (school, within_groups="each pair its own").
"""

import numpy as np
import pytest

import simplydata as sdata


def _said(capsys) -> str:
    return " ".join(capsys.readouterr().out.split())


def test_a_singular_fit_with_own_slopes_is_not_called_unsettled(capsys, needs_r):
    # R lme4::lmer(marks ~ hours + (1 + hours | school)): "boundary (singular) fit", correlation -1, and converged
    sdata.get_example("school").explain("marks", using=["hours"], grouped_by="school", own_slope_for="hours")
    out = _said(capsys)
    assert "Correlation of starting level and slope: -1.000." in out, out
    assert "the data cannot tell the slopes apart" in out
    assert "did not settle" not in out, out
    assert "statsmodels" not in out, out


def test_a_singular_count_model_is_not_called_unsettled(capsys, needs_r):
    # R lme4::glmer(days_absent ~ hours + (1 | school), family = poisson): variance 0, "boundary (singular) fit"
    sdata.get_example("school").explain("days_absent", using=["hours"], outcome="counts", grouped_by="school")
    out = _said(capsys)
    assert "(R calls this a singular fit)" in out, out
    assert "did not settle" not in out, out


ORDER = ["strongly disagree", "disagree", "neutral", "agree", "strongly agree"]


def test_an_ordinal_gee_says_when_statsmodels_projected_its_working_covariance(capsys):
    table = sdata.get_example("course_feedback")
    result = table.explain("teaching", using=["would_recommend"], outcome="ordered groups", in_order=ORDER,
                           grouped_by="programme", effects="for the whole population")
    out = _said(capsys)
    assert ("Note: statsmodels warned that the working covariance of some groups was not positive semi-definite "
            "and had to be projected") in out, out
    assert 'within_groups="independent"' in out.split("not positive semi-definite")[1]
    # the numbers are still statsmodels OrdinalGEE's own
    assert result.get_cell_at('would_recommend (disagree)', "odds ratio") == pytest.approx(0.0869, abs=5e-4)


def test_an_ordinal_gee_with_independence_has_no_such_note(capsys):
    sdata.get_example("course_feedback").explain("teaching", using=["would_recommend"], outcome="ordered groups",
                                                 in_order=ORDER, grouped_by="programme",
                                                 effects="for the whole population", within_groups="independent")
    assert "positive semi-definite" not in _said(capsys)


def test_classes_inside_schools_reach_lme4s_optimum():
    """P3: explain(grouped_by=["school", "class"]) fits (1 | school/class) with statsmodels MixedLM. Its Powell search
    stopped short of the REML optimum (log-likelihood -616.183907 against lme4's -616.183892), so the slope of hours
    was 2.778933 against lme4's 2.779100. A BFGS step from there now reaches lme4's optimum (R lme4 4.6.2:
    lmer(marks ~ hours + (1 | school/class)), fixef 2.77909959889, REML log-likelihood -616.183891783)."""
    result = sdata.get_example("school").explain("marks", using=["hours"], grouped_by=["school", "class"])
    assert result.get_cell_at("hours", "estimate") == pytest.approx(2.77909959889, rel=1e-6)


def _seed_101_design():
    """A random design of the review of P3 (10 groups x 4 inner groups x 4 rows): Powell settles at log-likelihood
    -253.025925676; BFGS from there gets -253.025925673 but stops at |grad| 2e-6, short of gtol=1e-8, and warns. R
    lme4::lmer(y ~ x + (1 | g/c)) gives -253.025925673 with no messages."""
    rng = np.random.default_rng(101)
    ng, nc, per = int(rng.integers(6, 20)), int(rng.integers(2, 5)), int(rng.integers(2, 6))
    g = np.repeat(np.arange(ng), nc * per)
    c = np.tile(np.repeat(np.arange(nc), per), ng)
    n = len(g)
    x = rng.normal(size=n)
    y = (1 + 0.5 * x + rng.normal(size=ng)[g] * rng.uniform(0.3, 2)
         + rng.normal(size=ng * nc)[g * nc + c] * rng.uniform(0.2, 1) + rng.normal(size=n))
    return {"y": y.tolist(), "x": x.tolist(), "g": [f"g{i}" for i in g], "c": [f"c{i}" for i in c]}


def test_a_finer_step_that_is_thrown_away_does_not_call_the_fit_unsettled(capsys):
    sdata.table(_seed_101_design()).explain("y", using=["x"], grouped_by=["g", "c"])
    assert "did not settle" not in _said(capsys)


def test_classes_inside_schools_by_maximum_likelihood_settle():
    from simplydata.table.models import _nested_mixed

    df = sdata.get_example("school").as_pandas()  # the test reads the practice table; the package never does
    X = np.column_stack([np.ones(len(df)), df["hours"].to_numpy(dtype=float)])
    fit = _nested_mixed(X, df["marks"].to_numpy(dtype=float), df["school"].to_numpy(dtype=object),
                        df["class"].to_numpy(dtype=object), reml=False)
    assert fit["trouble"] is False


@pytest.mark.parametrize("messages, trouble", [
    (["boundary (singular) fit: see help('isSingular')"], False),
    (["boundary (singular) fit: see help('isSingular')",
      "Hessian is numerically singular: parameters are not uniquely determined"], True),
])
def test_only_lme4s_boundary_message_is_left_out(messages, trouble, needs_r):
    from simplydata._r import r_call
    from simplydata.table.models_r import LME4_TROUBLE

    out = r_call("list(trouble = " + LME4_TROUBLE.format(msgs="msgs") + ")", packages=(), what="a test",
                 msgs=np.asarray(messages, dtype=object))
    assert bool(out["trouble"][0]) is trouble


def test_a_gee_says_when_statsmodels_projected_its_working_covariance(capsys):
    sdata.get_example("school").explain("marks", using=["hours"], grouped_by="school",
                                        effects="for the whole population", within_groups="each pair its own")
    out = _said(capsys)
    assert ("Note: statsmodels warned that the working covariance of some groups was not positive semi-definite "
            "and had to be projected during the fit") in out, out
    assert 'within_groups="alike"' in out.split("not positive semi-definite")[1]


def test_a_gee_that_needs_no_projection_has_no_such_note(capsys):
    sdata.get_example("school").explain("marks", using=["hours"], grouped_by="school",
                                        effects="for the whole population")
    assert "positive semi-definite" not in _said(capsys)
