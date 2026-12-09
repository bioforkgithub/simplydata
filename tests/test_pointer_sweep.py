"""Pointer sweep (2026-11-30): the names and options that users of pandas, NumPy, SciPy, statsmodels, matplotlib,
seaborn and R type first, found by replicating their user guides, point to the simplydata word or option that does
the job. Each test here failed before the sweep (no pointer, a wrong "did you mean", or the wrong help page)."""

from __future__ import annotations

import inspect
import re

import pytest

import simplydata as sdata
from simplydata._errors import MissingWordError, SimplydataError
from simplydata.chart import Chart
from simplydata.numbers.numbers import NumberGrid, Numbers
from simplydata.table import Table


def _help(word, capsys) -> str:
    sdata.help(word)
    return capsys.readouterr().out


# ---------------------------------------------------------------- R names with a dot are looked up whole
# sdata.help("t.test") printed '"test=" is now called "test_method="' and then the find_how_many_needed page: the
# part after the dot answered for the whole R name.
WHOLE_R_NAMES = [
    ("t.test", "compare_averages_of"), ("lillie.test", "compare_shape_to"), ("grubbs.test", "show_rows_with_outliers"),
    ("SIGN.test", "compare_before_and_after"), ("exact.test", "compare_counts"), ("davies.test", "fit_line"),
    ("roc.test", "compare_accuracy"), ("power.t.test", "find_how_many_needed"), ("pwr.t.test", "find_how_many_needed"),
    ("pairwise.t.test", "compare_each_pair_of"), ("kappam.fleiss", "find_agreement_between"),
    ("mk.test", "find_trend_of"), ("Box.test", "find_autocorrelation_of"), ("adf.test", "check_steady_over_time"),
    ("kpss.test", "check_steady_over_time"), ("rayleigh.test", "compare_shape_to"),
    ("moran.test", "find_autocorrelation_of"), ("cpt.mean", "find_change_points_in"),
    ("cpt.var", "find_change_points_in"), ("return.level", "find_return_levels_of"),
    ("fisher.alpha", "add_diversity_columns"), ("model.sel", "compare_models"), ("design.rcbd", "make_design_table"),
    ("love.plot", "compare_balanced_groups_of"), ("moran.plot", "find_autocorrelation_of"),
    ("bland.altman.stats", "find_limits_of_agreement"), ("epi.2by2", "compare_risks"), ("epi.tests", "compare_to_truth"),
]


@pytest.mark.parametrize("typed, word", WHOLE_R_NAMES)
def test_an_r_name_with_a_dot_is_looked_up_whole(typed, word, capsys):
    out = _help(typed, capsys)
    assert f'no word called "{typed}": it is a name from other tools' in out, out[:300]
    assert f"{word}(" in out, out[:300]
    assert "is now called" not in out, out[:300]


@pytest.mark.parametrize("typed", ["bartels.test", "ww.test", "jonckheere.test"])
def test_an_unknown_r_test_never_gets_the_test_option_rename(typed, capsys):
    out = _help(typed, capsys)
    assert '"test=" is now called' not in out, out[:300]
    assert "find_how_many_needed()\n===" not in out, out[:300]


# ---------------------------------------------------------------- R, statsmodels and pandas names: a pointer
NAMES = [
    ("cohens_d", "compare_averages_of"), ("hedges_g", "compare_averages_of"), ("eta_squared", "explain"),
    ("DunnTest", "compare_each_pair_of"), ("dunnTest", "compare_each_pair_of"),
    ("games_howell_test", "compare_each_pair_of"), ("ScheffeTest", "compare_each_pair_of"),
    ("TukeyHSD", "compare_each_pair_of"), ("multcompLetters", "compare_each_pair_of"), ("exact2x2",
                                                                                         "compare_before_and_after"),
    ("lme", "explain"), ("mixedlm", "explain"), ("MixedLM", "explain"), ("aov_car", "compare_averages_of"),
    ("AnovaRM", "compare_averages_of"), ("multinom", "explain"), ("polr", "explain"), ("mice", "explain"),
    ("pool", "explain"), ("OLS", "explain"), ("GLM", "explain"), ("WLS", "explain"), ("GLS", "explain"),
    ("Logit", "explain"), ("OrderedModel", "explain"), ("PHReg", "explain_survival"), ("cox.zph", "explain_survival"),
    ("SurvfuncRight", "find_survival_over_time"), ("pairwise_tukeyhsd", "compare_each_pair_of"),
    ("proportions_ztest", "compare_percent_to"), ("TTestIndPower", "find_how_many_needed"),
    ("MICE", "explain"), ("PCA", "find_principal_components_of"), ("Factor", "find_hidden_factors_behind"),
    ("Table2x2", "compare_risks"), ("TreatmentEffect", "compare_balanced_groups_of"), ("resid", "add_predicted_column"),
    ("get_forecast", "forecast"), ("add_constant", "explain"), ("fit_regularized", "find_columns_that_predict"),
    ("influence_plot", "show_rows_that_pull_model"), ("pred_table", "compare_to_truth"),
    ("krippalpha", "find_agreement_between"), ("principal", "find_principal_components_of"), ("isoMDS", "add_nmds"),
    ("pam", "add_clusters"), ("daisy", "find_distances_between_rows"), ("Arima", "forecast"),
    ("BoxCox.lambda", "find_best_power_of"), ("adjustedsurv", "find_survival_over_time"),
    ("filter_rows", "keep_rows_where"), ("select_columns", "keep_columns"), ("delete_rows", "remove_rows_where"),
    ("find_mean_of", "find_average_of"), ("find_max_of", "find_biggest_of"), ("count_missing", "count_empty_cells_in"),
    ("check_if_empty", "count_rows"), ("draw_ecdf", "draw_cumulative_share"),
    ("draw_dose_response", "fit_dose_response"), ("draw_regression", "fit_line"), ("hide_spines", "hide_frame"),
]


@pytest.mark.parametrize("typed, word", NAMES)
def test_names_from_other_tools_point_to_the_word(typed, word, capsys):
    out = _help(typed, capsys)
    assert "name from other tools" in out, out[:300]
    assert f"{word}(" in out, out[:300]


@pytest.mark.parametrize("typed, wrong", [("eta_squared", "make_square"), ("polr", "poles"), ("pool", "poles"),
                                          ("aov_ez", 'sdata.help("save")')])
def test_no_wrong_did_you_mean_for_r_names(typed, wrong, capsys):
    assert wrong not in _help(typed, capsys)


def test_deming_and_mcreg_point_to_deming_not_the_major_axis(capsys):
    for typed in ("deming", "mcreg"):
        out = _help(typed, capsys)
        assert 'test_method="deming"' in out and "standardised major axis" not in out, out


def test_icc_names_both_readings(capsys):
    out = _help("icc", capsys)
    assert "find_agreement_between(" in out and 'grouped_by="school"' in out, out


def test_a_missing_table_word_with_an_r_name_points_too():
    table = sdata.get_example("school")
    with pytest.raises(MissingWordError, match=r"compare_averages_of\("):
        table.cohens_d("marks", "breakfast")
    with pytest.raises(MissingWordError, match=r'grouped_by="school"'):
        table.mixedlm("marks ~ hours", groups="school")


@pytest.mark.parametrize("name, said", [("glm", "explain("), ("fft", "take_fourier_transform"),
                                        ("cohens_d", "compare_averages_of("), ("OLS", "explain("),
                                        ("draw_histogram", "chart = sdata.chart(table), then chart.draw_histogram"),
                                        ("keep_rows_where", "table.keep_rows_where(...)")])
def test_sdata_dot_a_name_from_another_list_points_to_the_word(name, said):
    with pytest.raises(MissingWordError) as caught:
        getattr(sdata, name)
    assert said in str(caught.value), str(caught.value)


# ---------------------------------------------------------------- option names from other tools: a pointer
OPTION_CALLS = [
    (lambda t: t.compare_average_to("marks", mu=60), "value="),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="breakfast", var_equal=True), 'test_method="student"'),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="breakfast", equal_var=True), 'test_method="student"'),
    (lambda t: t.compare_averages_of("marks", for_each_group_in="breakfast", paired=True), "matched_by="),
    (lambda t: t.compare_each_pair_of("marks", for_each_group_in="class", p_adjust="BH"), "Holm"),
    (lambda t: t.compare_each_pair_of("marks", for_each_group_in="class", method="bh"), "Holm"),
    (lambda t: t.explain("passed", using=["hours"], family="binomial"), 'outcome="yes or no"'),
    (lambda t: t.explain("marks", using=["hours"], groups="school"), 'grouped_by="flask"'),
    (lambda t: t.explain("marks", using=["hours"], random="~1|school"), "grouped_by="),
    (lambda t: t.explain("marks", using=["hours"], grouped_by="school", re_formula="~hours"), "own_slope_for="),
    (lambda t: t.explain("marks", using=["hours"], grouped_by="school", corstr="ar1"), "within_groups="),
    (lambda t: t.explain("marks", using=["hours"], cov_type="HC3"), "robust_errors=True"),
    (lambda t: t.explain("marks", using=["class"], typ=2), 'table_of_tests="type 2"'),
    (lambda t: t.explain("marks", using=["hours"], q=0.5), "for_percentile=50"),
    (lambda t: t.explain("marks", using=["hours"], tau=0.5), "for_percentile=50"),
    (lambda t: t.explain("days_absent", using=["hours"], exposure="sleep"), "time="),
    (lambda t: t.find_columns_that_predict("marks", using=["hours", "sleep"], alpha=0.5), '"elastic net"'),
]


@pytest.mark.parametrize("call, said", OPTION_CALLS)
def test_r_and_statsmodels_option_names_point_to_the_option(call, said):
    with pytest.raises(SimplydataError) as caught:
        call(sdata.get_example("school"))
    text = str(caught.value)
    assert "a name from another tool" in text and said in text, text


@pytest.mark.parametrize("call, said", [
    (lambda: sdata.find_how_many_needed(d=0.5, power=0.8), "effect_size="),
    (lambda: sdata.find_how_many_needed(effect_size=0.5, sig_level=0.05), "significance="),
    (lambda: sdata.find_chance_of_finding(effect_size=0.5, n=30), "values_per_group="),
    (lambda: sdata.find_chance_of_finding(effect_size=0.5, nobs1=64), "values_per_group="),
    (lambda: sdata.chart().draw_lines(x=[1, 2], y=[1, 2], linewidth=3), "thickness="),
    (lambda: sdata.chart().draw_lines(x=[1, 2], y=[1, 2], linestyle="--"), "dashed=True"),
    (lambda: sdata.chart().draw_dots(x=[1, 2], y=[1, 2], alpha=0.3), "transparency=0.7"),
    (lambda: sdata.chart().draw_dots(x=[1, 2], y=[1, 2], s=50), "size="),
    (lambda: sdata.chart().draw_dots(x=[1, 2], y=[1, 2], marker="s"), "shape="),
    (lambda: sdata.chart().draw_histogram(x=[1, 2, 2, 3], density=True), 'show="density"'),
    (lambda: sdata.chart().draw_lines(x=[1, 2], y=[1, 2], title="T"), "write_title_on_top"),
    (lambda: sdata.chart(figsize=(5, 3)), "set_size"),
    (lambda: sdata.number_grid([[1, 2], [3, 4]]).find_total(axis=0), 'in_each="column"'),
    (lambda: sdata.find_area_under("a*x**2 + b", between=[0, 1], args=(2, 1)), "known="),
    (lambda: sdata.make_window_shape("hann", how_many=8, symmetric=True), "periodic=False"),
])
def test_other_tools_option_names_point_to_the_option(call, said):
    with pytest.raises(SimplydataError) as caught:
        call()
    text = str(caught.value)
    assert "a name from another tool" in text and said in text, text


def _words_called(name):
    """Every word called name: on sdata, a table, a chart, numbers or a grid."""
    found = [getattr(owner, name) for owner in (Table, Chart, Numbers, NumberGrid)
             if callable(getattr(owner, name, None))]
    if name in sdata.__all__:
        found.append(getattr(sdata, name))
    return found


def test_every_option_pointer_names_real_words_and_real_options():
    """Each entry names words that exist; each word holds the options the pointer sends to (needs=) and never the
    option pointed from; each simplydata call written in the text names a word with those options."""
    from simplydata._option_pointers import OPTION_POINTERS

    problems = []
    for option, entries in OPTION_POINTERS.items():
        for words, needs, text in entries:
            for name in words or ():
                funcs = _words_called(name)
                if not funcs:
                    problems.append(f"{option}=: no word called {name}")
                for func in funcs:
                    params = inspect.signature(func).parameters
                    if option in params:
                        problems.append(f"{option}=: {name}() has that option itself")
                if funcs and not any(all(n in inspect.signature(f).parameters for n in needs) for f in funcs):
                    problems.append(f"{option}=: {name}() lacks {needs}, so its pointer is never given")
            for owner_name, word, call in re.findall(r"((?:sdata|table|chart))\.(\w+)(\([^()]*(?:\([^()]*\))?[^()]*\))",
                                                    text):
                funcs = _words_called(word)
                if not funcs:
                    problems.append(f"{option}=: {owner_name}.{word} is no word")
                    continue
                given = re.findall(r"(\w+)=", call)
                if not any(all(g in inspect.signature(f).parameters for g in given) for f in funcs):
                    problems.append(f"{option}=: {owner_name}.{word}{call} gives an option the word lacks")
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("call, said", [
    (lambda: sdata.number_list([3, 1, 4]).tolist(), "as_numpy()"),
    (lambda: sdata.number_grid([[1, 2], [3, 4]]).T, "grid.swap_rows_and_columns()"),
    (lambda: sdata.number_grid([[1, 2], [3, 4]]).dtype, "grid.as_numpy()"),
    (lambda: sdata.number_grid([[1, 2], [3, 4]]).flat, "grid.get_all_numbers()"),
])
def test_numpy_array_names_on_numbers_and_grids_point_to_the_word(call, said):
    with pytest.raises(MissingWordError) as caught:
        call()
    assert said in str(caught.value), str(caught.value)


def test_numpy_t_on_a_list_never_points_to_a_grid_word():
    with pytest.raises(MissingWordError) as caught:
        sdata.number_list([3, 1, 4]).T
    assert "swap_rows_and_columns" not in str(caught.value), str(caught.value)


def test_sdata_dot_a_name_with_two_meanings_gives_both():
    with pytest.raises(MissingWordError) as caught:
        sdata.vstack
    text = str(caught.value)
    assert "add_rows_from" in text and text.count("vstack:") >= 2, text


def test_r_k_and_dist_point_to_their_options():
    trial = sdata.get_example("trial")
    with pytest.raises(SimplydataError, match='distribution="weibull"'):
        trial.explain_survival(time="days", event="died", using=["age"], dist="weibull")
    meadow = sdata.get_example("meadow")
    with pytest.raises(SimplydataError, match="dimensions=3"):
        meadow.add_nmds(columns=["clover", "daisy", "buttercup"], k=3)


def test_tost_names_point_to_same_within(capsys):
    assert "same_within=" in _help("t_TOST", capsys)
