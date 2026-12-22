"""S3d-3, Bayesian methods: test_method="bayesian" on compare_averages_of, compare_before_and_after, compare_average_to,
find_correlation_between and compare_counts_of (R BayesFactor), and on explain and check_model_of (R rstanarm).

The numbers are checked against R with the same seed (the same draws), against long runs within four Monte Carlo
standard errors (MCSE), and the printouts for the S3c-L11 rules: the prior is named, the credible interval is
explained, with_seed= is printed, there is no p-value and no verdict word, and convergence warnings come before any
estimate. rstanarm is a large optional R package: its tests need it (SIMPLYDATA_REQUIRE_R=1 makes them fail, not skip,
when it is missing, as in CI).
"""

import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from conftest import r_table
from simplydata import SimplydataError
from simplydata._errors import SimplydataTypeError
from simplydata.table import bayes_r, bayes_words
from conftest import example_frame

DATA = Path(__file__).resolve().parents[1] / "validation" / "data"
VERDICT_WORDS = re.compile(r"significant|strong evidence|moderate evidence|anecdotal|proves|p-value =|\(p [=<]",
                           re.IGNORECASE)


def _sleep():
    d = r_table("sleep.csv")
    return sdata.table(d.assign(group=d["group"].map({1: "drug 1", 2: "drug 2"})))


def _sleep_wide():
    d = r_table("sleep.csv")
    return sdata.table(pd.DataFrame({"drug_1": d["extra"][:10].to_numpy(), "drug_2": d["extra"][10:].to_numpy()}))


def _need(packages):
    from simplydata._r import r_ready

    if not r_ready(packages):
        if os.environ.get("SIMPLYDATA_REQUIRE_R") == "1":
            pytest.fail(f"SIMPLYDATA_REQUIRE_R=1 but R or {', '.join(packages)} is missing")
        pytest.skip(f"needs R with {', '.join(packages)}")


@pytest.fixture
def needs_bayesfactor():
    _need(bayes_r.LIGHT_PACKAGES)


@pytest.fixture
def needs_rstanarm():
    _need(bayes_r.HEAVY_PACKAGES)


def _plain_rules(out):
    assert "credible interval: given the data and the prior, a 95 % chance" in out
    assert "with_seed=1" in out
    assert not VERDICT_WORDS.search(out), VERDICT_WORDS.search(out)


# ---------------------------------------------------------------- the light route: BayesFactor
def test_two_groups_give_the_bayes_factor_and_the_interval(needs_bayesfactor, capsys):
    r = _sleep().compare_averages_of("extra", for_each_group_in="group", test_method="bayesian").as_pandas()
    out = capsys.readouterr().out
    assert r["Bayes factor"][0] == pytest.approx(1.265925, rel=1e-6)  # BayesFactor's documentation: 1.27
    assert r["prior width"][0] == pytest.approx(np.sqrt(2) / 2)
    assert "The data are 1.27 times as likely if the averages of drug 1 and drug 2 differ as if they do not" in out
    assert "Cauchy prior on the effect size" in out and '"medium"' in out
    assert "There is no p-value" in out
    _plain_rules(out)
    assert r["difference 95 % credible interval low"][0] < r["difference"][0] < \
        r["difference 95 % credible interval high"][0]


def test_the_interval_is_r_with_the_same_seed(needs_bayesfactor):
    r = _sleep().compare_averages_of("extra", for_each_group_in="group", test_method="bayesian", with_seed=7).as_pandas()
    d = r_table("sleep.csv")
    from simplydata._r import r_call

    found = r_call('b <- BayesFactor::ttestBF(x = x, y = y, rscale = "medium"); '
                   'set.seed(7, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection"); '
                   'q <- summary(BayesFactor::posterior(b, iterations = 10000, progress = FALSE))$quantiles; '
                   'unname(q["beta (x - y)", c("2.5%", "50%", "97.5%")])', packages=("BayesFactor",),
                   x=d["extra"][:10].to_numpy(), y=d["extra"][10:].to_numpy())
    assert [r["difference 95 % credible interval low"][0], r["difference"][0],
            r["difference 95 % credible interval high"][0]] == pytest.approx(list(found), rel=1e-12)


def test_the_interval_is_within_monte_carlo_error_of_a_long_run(needs_bayesfactor):
    # The 10,000 draws of seed 1 have MCSE 0.027 (2.5 %), 0.012 (median) and 0.020 (97.5 %) (posterior::mcse_quantile
    # on these draws, 2026-11-21). A run of 200,000 draws (MCSE about a fifth of those) is the reference; four MCSE
    # of the short run leave a chance below 1 in 10,000 of a false failure for a correct interval.
    r = _sleep().compare_averages_of("extra", for_each_group_in="group", test_method="bayesian").as_pandas()
    d = r_table("sleep.csv")
    from simplydata._r import r_call

    long = r_call('b <- BayesFactor::ttestBF(x = x, y = y, rscale = "medium"); set.seed(2); '
                  'p <- BayesFactor::posterior(b, iterations = 200000, progress = FALSE); '
                  'unname(stats::quantile(as.numeric(p[, "beta (x - y)"]), c(0.025, 0.5, 0.975)))',
                  packages=("BayesFactor",), x=d["extra"][:10].to_numpy(), y=d["extra"][10:].to_numpy())
    ours = [r["difference 95 % credible interval low"][0], r["difference"][0],
            r["difference 95 % credible interval high"][0]]
    for got, ref, mcse in zip(ours, long, (0.027, 0.012, 0.020)):
        assert abs(got - ref) < 4 * mcse


def test_paired_and_one_column(needs_bayesfactor, capsys):
    r = _sleep_wide().compare_before_and_after("drug_1", "drug_2", test_method="bayesian").as_pandas()
    assert r["Bayes factor"][0] == pytest.approx(17.25888, rel=1e-6)  # the example of R ttestBF's help
    out = capsys.readouterr().out
    assert "The data are 17.3 times as likely if the values changed on average" in out
    _plain_rules(out)
    one = _sleep_wide().compare_average_to("drug_1", 1, test_method="bayesian").as_pandas()
    # the posterior is that of the average minus 1 (the values average 0.75), not of the average itself
    assert one["difference"][0] < 0
    assert one["Bayes factor"][0] == pytest.approx(0.3356663, rel=1e-6)  # R ttestBF(x, mu = 1)
    out = capsys.readouterr().out
    assert "times as likely if it is 1 as if the average differs from 1" in out


def test_prior_width_changes_the_bayes_factor_and_is_printed(needs_bayesfactor, capsys):
    t = _sleep()
    medium = t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian").as_pandas()
    wide = t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian", prior_width="wide").as_pandas()
    number = t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian", prior_width=0.5).as_pandas()
    assert wide["prior width"][0] == pytest.approx(1.0) and number["prior width"][0] == pytest.approx(0.5)
    assert wide["Bayes factor"][0] != pytest.approx(medium["Bayes factor"][0])
    assert 'rscale = "wide"' in capsys.readouterr().out


def test_correlation_and_counts(needs_bayesfactor, capsys):
    m = sdata.table(r_table("mtcars.csv"))
    r = m.find_correlation_between("mpg", "wt", test_method="bayesian").as_pandas()
    assert r["Bayes factor"][0] == pytest.approx(1.3286626e7, rel=1e-6)
    assert r["prior width"][0] == pytest.approx(1 / 3)
    assert -1 < r["r 95 % credible interval low"][0] < r["r"][0] < r["r 95 % credible interval high"][0] < 0
    out = capsys.readouterr().out
    assert "more than a million times as likely" in out and "JASP's default width is 1" in out
    _plain_rules(out)
    c = sdata.table(r_table("mtcars.csv").astype({"am": str, "vs": str}))
    r = c.compare_counts_of("am", for_each_group_in="vs", test_method="bayesian").as_pandas()
    assert r["Bayes factor"][0] == pytest.approx(0.6313164, rel=1e-6)
    from simplydata._r import r_call

    mt = r_table("mtcars.csv")
    same = r_call("tab <- table(factor(vs), factor(am)); "
                  "b <- BayesFactor::contingencyTableBF(tab, sampleType = 'indepMulti', fixedMargin = 'rows'); "
                  "set.seed(1, kind = 'Mersenne-Twister', normal.kind = 'Inversion', sample.kind = 'Rejection'); "
                  "q <- summary(BayesFactor::posterior(b, iterations = 10000, progress = FALSE))$quantiles; "
                  "unname(q['omega[1,2]', c('2.5%', '50%', '97.5%')])", packages=("BayesFactor",),
                  vs=mt["vs"].to_numpy(dtype=float), am=mt["am"].to_numpy(dtype=float))
    assert [r["share 1 in 0 95 % credible interval low"][0], r["share 1 in 0"][0],
            r["share 1 in 0 95 % credible interval high"][0]] == pytest.approx(list(same), rel=1e-12)
    out = capsys.readouterr().out
    assert "independent multinomial sampling" in out and "Gunel-Dickey" in out
    _plain_rules(out)


@pytest.mark.parametrize("call, message", [
    (lambda t: t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian",
                                     p_value_by="shuffling"),
     "p_value_by= cannot be used with test_method=\"bayesian\""),
    (lambda t: t.compare_averages_of("extra", for_each_group_in="group", prior_width="wide"),
     "prior_width= sets the prior"),
    (lambda t: t.compare_averages_of("extra", for_each_group_in="group", bayesian="yes"), "test_method=\"bayesian\""),
    (lambda t: t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian", prior_width=-1),
     "prior_width= takes"),
    (lambda t: t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian", with_seed=1.5),
     "with_seed= is a whole number"),
    (lambda t: t.compare_average_to("extra", 1, with_seed=3), "leave it out"),
    (lambda t: t.find_correlation_between("extra", "ID", "extra", test_method="bayesian"), "two different columns"),
    (lambda t: t.compare_counts_of("group", for_each_group_in="ID", bayesian=True, test_method="fisher"),
     'bayesian=True is now called test_method="bayesian" (the old name stopped working in version 0.4.0).'),
])
def test_wrong_bayesian_calls_are_explained(call, message):
    t = sdata.table(r_table("sleep.csv").assign(group=lambda d: d["group"].astype(str)))
    with pytest.raises(SimplydataError, match=re.escape(message)):
        call(t)


def test_numpy_false_stops_with_the_new_name(capsys):
    t = sdata.table(pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0, 2.5, 3.5], "g": list("aaabbb")}))
    with pytest.raises(SimplydataTypeError, match=re.escape(  # the old switch stopped working in version 0.4.0
            "bayesian= is now called test_method= (the old name stopped working in version 0.4.0).")):
        t.compare_averages_of("x", for_each_group_in="g", bayesian=np.False_)
    r = t.compare_averages_of("x", for_each_group_in="g").as_pandas()
    assert "p-value" in r.columns and "Bayes factor" not in r.columns


def test_polars_tables_work_the_bayesian_way(needs_bayesfactor):
    pl = pytest.importorskip("polars")
    d = r_table("sleep.csv")
    pandas_answer = _sleep().compare_averages_of("extra", for_each_group_in="group", test_method="bayesian").as_pandas()
    t = sdata.table(pl.from_pandas(d.assign(group=d["group"].map({1: "drug 1", 2: "drug 2"}))))
    polars_answer = t.compare_averages_of("extra", for_each_group_in="group", test_method="bayesian").as_pandas()
    assert polars_answer["Bayes factor"][0] == pytest.approx(pandas_answer["Bayes factor"][0], rel=1e-12)
    assert polars_answer["difference"][0] == pytest.approx(pandas_answer["difference"][0], rel=1e-12)


def test_three_groups_are_refused(needs_bayesfactor):
    with pytest.raises(SimplydataError, match="2 groups"):
        sdata.table(sdata.get_example("marks")).compare_averages_of("marks", for_each_group_in="class", test_method="bayesian")


def test_without_r_the_bayesian_words_say_what_to_install():
    from simplydata._r import r_ready

    if r_ready(bayes_r.LIGHT_PACKAGES):
        pytest.skip("BayesFactor is installed here")
    with pytest.raises(SimplydataError, match="BayesFactor"):
        _sleep().compare_averages_of("extra", for_each_group_in="group", test_method="bayesian")


# ---------------------------------------------------------------- the heavy route: rstanarm
def test_convergence_warnings_say_what_to_do():
    found = {"par": ["a", "b"], "rhat": np.array([1.002, 1.05]), "ess_bulk": np.array([900.0, 120.0]),
             "ess_tail": np.array([800.0, 90.0]), "divergent": 3, "treedepth": 0, "draws": 4000}
    warnings, summary = bayes_words.convergence(found)
    text = " ".join(warnings)
    assert "R-hat not below 1.01 for 1 of 2" in text and "largest 1.050" in text and "too few effective draws" in text
    assert "3 divergent transitions" in text and text.count("What to do") == 3
    good = dict(found, rhat=np.array([1.0, 1.001]), ess_bulk=np.array([900.0, 1000.0]),
                ess_tail=np.array([800.0, 700.0]), divergent=0)
    assert bayes_words.convergence(good)[0] == []
    assert "R-hat at most 1.001 (rank-normalised; the guide is below 1.01)" in bayes_words.convergence(good)[1]


def test_r_hat_is_printed_to_3_decimals_and_1_01_itself_fails_the_guide():
    """Fix of the chapter 21 checks (2026-12-18): the guide is R-hat below 1.01 (Vehtari et al. 2021; Stan's warnings
    page), so 1.01 itself gets the warning; and R-hat has 3 decimals, so 1.006 and 1.012 no longer both print 1.01."""
    found = {"par": ["a", "b"], "rhat": np.array([1.0, 1.006]), "ess_bulk": np.array([900.0, 1000.0]),
             "ess_tail": np.array([800.0, 700.0]), "divergent": 0, "treedepth": 0, "draws": 4000}
    warnings, summary = bayes_words.convergence(found)
    assert warnings == [] and summary.startswith("Convergence: R-hat at most 1.006 (rank-normalised; the guide is "
                                                 "below 1.01), ")
    warnings, summary = bayes_words.convergence(dict(found, rhat=np.array([1.0, 1.01])))
    assert len(warnings) == 1 and warnings[0].startswith("Warning: the 4 chains do not agree (R-hat not below 1.01 "
                                                         "for 1 of 2 parameters, largest 1.010)")
    assert "R-hat at most 1.010" in summary


def _fake_t_test(*args, **kwargs):
    return {"bf": 42175.0, "bf_against": 1 / 42175.0, "error": 1e-6, "width": 2 ** 0.5 / 2,
            "est": [3.49, 5.61, 7.69], "effect": [0.2, 0.3, 0.4]}


def test_the_printouts_credit_the_width_and_say_how_the_number_is_taken_away(monkeypatch, capsys):
    """Fix of the chapter 21 checks: Rouder et al. 2009 used width 1 (0.707 is BayesFactor's default), and the note of
    compare_average_to names the number taken away. The R call is replaced by fixed numbers: only the words are
    checked here (the numbers against R are in the tests above)."""
    monkeypatch.setattr(bayes_r, "t_test", _fake_t_test)
    t = sdata.table({"bp": [121.0, 125.0, 130.0, 118.0, 127.0, 133.0]})
    bayes_words.one_column(t, "bp", 120, np.array([121.0, 125.0, 130.0, 118.0, 127.0, 133.0]), "medium", 1)
    out = capsys.readouterr().out
    assert ('width 0.707 ("medium", BayesFactor\'s default; the JZS prior of Rouder et al. 2009, who used width 1))'
            in out)
    assert ("(BayesFactor's posterior() has no mu =, so 120 is taken away from each value first, as ttestBF does for "
            "its Bayes factor.)") in out


def test_the_counts_printout_says_each_value_of_the_column(monkeypatch, capsys):
    share = {(g, v): [0.1, 0.2, 0.3] for g in ("ward A", "ward B") for v in ("no", "yes")}
    monkeypatch.setattr(bayes_r, "counts", lambda *a, **k: {"bf": 0.568, "bf_against": 1 / 0.568, "error": 1e-6,
                                                            "share": share})
    t = sdata.table({"infected": ["no", "yes"] * 4, "ward": ["ward A"] * 4 + ["ward B"] * 4})
    bayes_words.counts(t, "infected", "ward", ["no", "yes"] * 4, ["ward A"] * 4 + ["ward B"] * 4, ["no", "yes"],
                       ["ward A", "ward B"], 1)
    assert capsys.readouterr().out.startswith('Comparing how often each value of "infected" turns up in each "ward", '
                                              "the Bayesian way (8 rows).")


def test_warnings_come_before_the_estimates(needs_rstanarm, monkeypatch, capsys):
    real = bayes_r.stan_model

    def troubled(model, seed):
        found = real(model, seed)
        found["rhat"] = found["rhat"] + 0.2
        return found

    monkeypatch.setattr(bayes_r, "stan_model", troubled)
    sdata.table(sdata.get_example("school")).explain("marks", using=["hours"], test_method="bayesian")
    out = capsys.readouterr().out
    assert out.index("Warning: the 4 chains do not agree") < out.index("Explaining")
    real_check = bayes_r.predictive_check

    def troubled_check(model, seed, prior_only=False):
        found = real_check(model, seed, prior_only)
        found["divergent"] = 2
        return found

    monkeypatch.setattr(bayes_r, "predictive_check", troubled_check)
    sdata.table(sdata.get_example("school")).check_model_of("marks", using=["hours"], test_method="bayesian")
    out = capsys.readouterr().out
    assert out.index("Warning: 2 divergent transitions") < out.index("Posterior predictive check")


def test_explain_matches_r_and_a_long_run(needs_rstanarm, capsys):
    mt = r_table("mtcars.csv")
    r = sdata.table(mt).explain("mpg", using=["wt", "hp"], test_method="bayesian").as_pandas().set_index("term")
    out = capsys.readouterr().out
    prior = out[out.index("Prior used"):out.index("Convergence:")]
    assert "normal(location" in prior, out
    assert "R-hat at most" in out
    assert "There are no p-values" in out and "seed = with_seed" in out
    _plain_rules(out)
    from simplydata._r import r_call

    long = r_call("m <- rstanarm::stan_glm(mpg ~ wt + hp, data = data.frame(mpg, wt, hp), seed = 2, refresh = 0, "
                  "cores = 1, iter = 20000); ci <- rstanarm::posterior_interval(m, prob = 0.95); "
                  "c(unname(coef(m)['wt']), ci['wt', 1], ci['wt', 2])", packages=bayes_r.HEAVY_PACKAGES,
                  mpg=mt["mpg"].to_numpy(dtype=float), wt=mt["wt"].to_numpy(dtype=float),
                  hp=mt["hp"].to_numpy(dtype=float))
    # MCSE of the 4000 draws for wt (posterior::mcse_median, mcse_quantile; 2026-11-21): 0.018, 0.036, 0.046
    ours = [r.loc["wt", "estimate"], r.loc["wt", "95 % credible interval low"],
            r.loc["wt", "95 % credible interval high"]]
    for got, ref, mcse in zip(ours, long, (0.018, 0.036, 0.046)):
        assert abs(got - ref) < 4 * mcse
    assert (r["R-hat"].dropna() < 1.01).all() and (r["effective draws (middle)"].dropna() > 400).all()


def test_yes_or_no_gives_odds_ratios_and_the_mixed_model_runs(needs_rstanarm, capsys):
    mt = r_table("mtcars.csv")
    r = sdata.table(mt).explain("am", using=["wt"], outcome="yes or no", test_method="bayesian").as_pandas()
    from simplydata._r import r_call

    found = r_call("m <- rstanarm::stan_glm(am ~ wt, data = data.frame(am, wt), family = binomial(), seed = 1, "
                   "refresh = 0, cores = 1); unname(exp(coef(m)))", packages=bayes_r.HEAVY_PACKAGES,
                   am=mt["am"].to_numpy(dtype=float), wt=mt["wt"].to_numpy(dtype=float))
    assert r["estimate"].tolist() == pytest.approx(list(found), rel=1e-12)
    assert "odds ratio" in capsys.readouterr().out
    g = sdata.table(sdata.get_example("school")).explain("marks", using=["hours"], grouped_by="school",
                                                        test_method="bayesian").as_pandas()
    row = g.set_index("term").loc['variance between the "school" groups']
    assert row["95 % credible interval low"] < row["estimate"] < row["95 % credible interval high"]
    out = capsys.readouterr().out
    assert "stan_glmer(marks ~ hours + (1 | school)" in out
    if row["R-hat"] >= bayes_words.RHAT_GUIDE:
        # rstanarm's 4 chains x 2000 (simplydata's defaults) gave R-hat 1.011 here on Windows with CRAN's packages of
        # 2026-12-07 (below 1.01 on Linux and macOS). The promise then: the warning with what to do comes before any
        # estimate, and what it advises (the same model in R with iter = 4000) brings every R-hat below 1.01.
        assert out.index("Warning: the 4 chains do not agree") < out.index("Explaining")
        assert bayes_words.WHAT_TO_DO in out
        school = example_frame("school")
        rhat = r_call("d <- data.frame(y = y, x = x, g = factor(g)); "
                      "m <- rstanarm::stan_glmer(y ~ x + (1 | g), data = d, chains = 4L, iter = 4000L, seed = 1L, "
                      "refresh = 0, cores = 1L); "
                      "max(posterior::summarise_draws(posterior::as_draws_array(as.array(m)), 'rhat')$rhat)",
                      packages=bayes_r.HEAVY_PACKAGES, y=school["marks"].to_numpy(dtype=float),
                      x=school["hours"].to_numpy(dtype=float), g=pd.factorize(school["school"])[0].astype(float))
        assert float(np.ravel(rhat)[0]) < bayes_words.RHAT_GUIDE


def test_explain_refuses_what_it_does_not_fit():
    t = sdata.table(sdata.get_example("school"))
    with pytest.raises(SimplydataError, match="robust_errors= cannot be used with test_method=\"bayesian\""):
        t.explain("marks", using=["hours"], test_method="bayesian", robust_errors=True)
    with pytest.raises(SimplydataError, match='outcome="numbers", "yes or no" or "counts"'):
        t.explain("marks", using=["hours"], test_method="bayesian", outcome="positive numbers")


def test_check_model_draws_the_predictive_checks(needs_rstanarm, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    t = sdata.table(sdata.get_example("school"))
    chart = t.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian")
    numbers = chart._check_numbers
    assert numbers["made"].shape == (50, 256) and len(numbers["observed"]) == 256
    from simplydata._r import r_call

    d = example_frame("school")
    same = r_call("m <- rstanarm::stan_glm(marks ~ hours + breakfast, data = data.frame(marks, hours, breakfast = "
                  "factor(breakfast)), seed = 1, refresh = 0, cores = 1); "
                  "yrep <- rstanarm::posterior_predict(m, draws = 50, seed = 1); r <- range(c(marks, yrep)); "
                  "stats::density(yrep[3, ], from = r[1], to = r[2], n = 256)$y", packages=bayes_r.HEAVY_PACKAGES,
                  marks=d["marks"].to_numpy(dtype=float), hours=d["hours"].to_numpy(dtype=float),
                  breakfast=d["breakfast"].to_numpy(dtype=str))
    assert numbers["made"][2] == pytest.approx(np.asarray(same), rel=1e-9)
    out = capsys.readouterr().out
    assert "Posterior predictive check" in out and "posterior_predict(draws = 50" in out
    prior = t.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian", show="prior check")
    # the prior allows far more than the data: its made-up sets spread wider than the data
    assert np.ptp(prior._check_numbers["grid"]) > np.ptp(numbers["grid"])
    assert "prior_PD = TRUE" in capsys.readouterr().out
    # privacy: nothing was written in the working folder (rstanarm's models are compiled when it is installed)
    assert list(tmp_path.iterdir()) == []


def test_check_model_refuses_show_without_bayesian():
    t = sdata.table(sdata.get_example("school"))
    with pytest.raises(SimplydataError, match="go with test_method=\"bayesian\""):
        t.check_model_of("marks", using=["hours"], show="prior check")
    with pytest.raises(SimplydataError):
        t.check_model_of("marks", using=["hours"], test_method="bayesian", show="posterior")


def test_the_prior_is_printed_after_envstats_is_attached(needs_rstanarm, capsys):
    # EnvStats exports its own print(), which hid rstanarm's print method for prior_summary() once an earlier word had
    # attached EnvStats (found in the full suite); base::print() is used for that reason
    from simplydata._r import r_call

    # EnvStats is detached again at the end (when this test attached it): attached, its predict() also hides R's,
    # and MASS's predict() of an lda fit in a later test of the same process stopped with "object 'x' not found"
    # (pytest-xdist, PR #79)
    attached_before = bool(r_call('"package:EnvStats" %in% search()', _cite=False)[0])
    r_call("1", packages=("EnvStats",))
    try:
        sdata.table(sdata.get_example("school")).explain("marks", using=["hours"], test_method="bayesian")
        out = capsys.readouterr().out
        assert "Adjusted prior" in out and "$prior" not in out
    finally:
        if not attached_before:
            r_call('detach("package:EnvStats"); 1', _cite=False)


def test_check_model_gives_its_numbers_as_a_table(needs_rstanarm, capsys):
    # words-and-fixes: show="numbers" gives back R-hat, effective draws, divergences and the predictive check
    t = sdata.table(sdata.get_example("school"))
    numbers = t.check_model_of("marks", using=["hours", "breakfast"], test_method="bayesian", show="numbers")
    assert numbers.get_column_names() == ["check", "term", "at", "value", "low", "high"]
    rhat = sdata.table(numbers).keep_rows_where("check", is_equal_to="R-hat")
    assert all(0.99 < v < 1.05 for v in rhat.get_column("value"))
    band = sdata.table(numbers).keep_rows_where("term", is_equal_to="density of the made-up sets (median, 90 % range)")
    assert len(band) == 256
    assert all(low <= value <= high for low, value, high in zip(band.get_column("low"), band.get_column("value"),
                                                                band.get_column("high")))
    assert 'show="numbers"' in capsys.readouterr().out
