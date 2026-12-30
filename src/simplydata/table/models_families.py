"""explain() for the GLM families and count models of statsmodels batch 4 (approved by Manish 2026-12-03, "all
seven with your recommendations"; design_evidence_private/statsmodels_names_2026-12-02.md, 4.1 to 4.8). Called from
ModelWords.explain (models.py) through table/models_more.py; never changes the table. Every number comes from
statsmodels; each choice is checked against statsmodels called directly and against R in
tests/test_statsmodels_batch4.py.

* outcome="positive numbers or zero": Tweedie regression for amounts that are often exactly 0, otherwise positive
  (catch, biomass, claims), statsmodels GLM(family=Tweedie(var_power=1.5, link=Log())), as R glm(family =
  statmod::tweedie(var.power = 1.5, link.power = 0)). spread_power= sets the power (between 1 and 2, where a value
  can be exactly 0); link= a number gives a power link (statsmodels links.Power, R link.power =).
* outcome="positive numbers with a long tail": inverse Gaussian regression, statsmodels GLM(family=InverseGaussian),
  with a log link as outcome="positive numbers" (Gamma) has, so the effects are ratios of averages; link="inverse
  squared" (statsmodels' and R's own default), "inverse" or "identity". AIC and BIC as R logLik(): the dispersion
  taken as deviance / n and counted as one more value.
* outcome="counts with any spread": generalised Poisson regression, statsmodels GeneralizedPoisson(p=1), for counts
  that vary less, or more, than Poisson allows (the same estimates as R VGAM::vglm(family = genpoisson1)).
* outcome="counts that vary a lot" with spread_power=1 (or another power than the default 2): statsmodels
  NegativeBinomialP(p=spread_power); spread_power=1 is NB1.
* outcome="counts above zero" and "counts above zero that vary a lot": zero-truncated Poisson and negative binomial
  regression, statsmodels TruncatedLFPoisson and TruncatedLFNegativeBinomialP(p=2) (R VGAM pospoisson and
  posnegbinomial).
* outcome="counts with many zeros and any spread": zero-inflated generalised Poisson regression, statsmodels
  ZeroInflatedGeneralizedPoisson(p=1, inflation="logit"), the generalised Poisson of "counts with any spread" with
  an extra-zeros part; zero_part_using= gives that part its own columns, as for "counts with many zeros".
* matched_by= with outcome="counts": conditional Poisson regression (statsmodels ConditionalPoisson; the same effects
  as R glm(family = poisson) with one level per set); with outcome="groups": conditional multinomial logit
  (statsmodels ConditionalMNLogit).
"""

from __future__ import annotations

import math
import warnings

import numpy as np

from .._errors import SimplydataError, SimplydataValueError
from .stat_tests import _label, _list_words, _num
from .summaries import _p_clause

Z95 = 1.959963984540054
TWEEDIE = "positive numbers or zero"
LONG_TAIL = "positive numbers with a long tail"
ANY_SPREAD = "counts with any spread"
ABOVE_ZERO = "counts above zero"
ABOVE_ZERO_A_LOT = "counts above zero that vary a lot"
ZEROS_ANY_SPREAD = "counts with many zeros and any spread"
FAMILY_OUTCOMES = (TWEEDIE, LONG_TAIL, ANY_SPREAD, ABOVE_ZERO, ABOVE_ZERO_A_LOT, ZEROS_ANY_SPREAD)
FAMILY_COUNTS = (ANY_SPREAD, ABOVE_ZERO, ABOVE_ZERO_A_LOT, ZEROS_ANY_SPREAD)
NB_P = "counts that vary a lot"  # with a spread_power= other than its default 2: statsmodels NegativeBinomialP
# link= of the two GLM families; the first is the default (the log link, as outcome="positive numbers" has)
FAMILY_LINKS = {TWEEDIE: ("log",), LONG_TAIL: ("log", "inverse squared", "inverse", "identity")}
TWEEDIE_POWER = 1.5
# the options of explain() each of these takes besides column=, using= and outcome=
# interval= and robust_errors= on each (coordinator's decision 2026-12-03): statsmodels conf_int(alpha=) and
# fit(cov_type="HC0" | "cluster"), the sandwiches statsmodels has for these models
FAMILY_OPTIONS = {TWEEDIE: ("link", "spread_power"), LONG_TAIL: ("link",), ANY_SPREAD: ("time",),
                  ABOVE_ZERO: ("time",), ABOVE_ZERO_A_LOT: ("time",),
                  ZEROS_ANY_SPREAD: ("time", "zero_part_using"), NB_P: ("time", "spread_power")}
FAMILY_OPTIONS = {k: v + ("interval", "robust_errors") for k, v in FAMILY_OPTIONS.items()}
# not "counts above zero that vary a lot": statsmodels 0.15 TruncatedLFNegativeBinomialP gives NaN for any p but 2
SPREAD_POWER_OUTCOMES = (NB_P, TWEEDIE)
MNLOGIT_SET_LIMIT = 8  # rows a set for ConditionalMNLogit: it goes through all n! orderings of each set
R_LINK = {"log": "log", "inverse squared": "1/mu^2", "inverse": "inverse", "identity": "identity"}


# ---------------------------------------------------------------------------- reading the options
def route(outcome, spread_power):
    """The outcome this module fits (None: explain()'s usual route). Checks spread_power= first."""
    if spread_power is not None:
        if isinstance(spread_power, bool) or not isinstance(spread_power, (int, float)) or \
                not math.isfinite(spread_power):
            raise SimplydataError("spread_power= is a number: how fast the spread grows with the average, such as "
                                  f"spread_power=1; not {spread_power!r}.")
        if outcome not in SPREAD_POWER_OUTCOMES:
            raise SimplydataError(
                "spread_power= sets how fast the spread grows with the average (the spread is the average to that "
                'power, times a number): with outcome="counts that vary a lot" (2 is the default, 1 gives NB1) and '
                '"positive numbers or zero" (between 1 and 2, 1.5 is the default), for example table.explain("days_absent", using=["hours"], '
                f'outcome="counts that vary a lot", spread_power=1); not with outcome={outcome!r}.')
        if outcome == NB_P:
            return None if spread_power == 2 else NB_P  # 2 is the usual negative binomial, R MASS::glm.nb()
    return outcome if isinstance(outcome, str) and outcome in FAMILY_OUTCOMES else None


def read_link(outcome, link):
    """link= of the GLM families: None for the default log link, a name, or a number (a power link)."""
    if outcome == TWEEDIE:
        if link is None or link == "log":
            return None
        if isinstance(link, (int, float)) and not isinstance(link, bool) and math.isfinite(link) and link != 0:
            return float(link)
        raise SimplydataError('link= for outcome="positive numbers or zero" is "log" (the default) or a number for a '
                              "power link, the expected value to that power, such as link=1/3 (as R "
                              f"statmod::tweedie(link.power = 1/3); 0 is the log link); not {link!r}.")
    allowed = FAMILY_LINKS[LONG_TAIL]
    if link is None or link == "log":
        return None
    if isinstance(link, str) and link in allowed:
        return link
    raise SimplydataError(f'link= for outcome="positive numbers with a long tail" is one of '
                          f'{_list_words(repr(a) for a in allowed)} ("log" is the default), not {link!r}.')


def read_power(outcome, spread_power):
    """The power of the spread: spread_power= or the default of the outcome."""
    if outcome == TWEEDIE:
        power = TWEEDIE_POWER if spread_power is None else float(spread_power)
        if not 1 < power < 2:
            raise SimplydataError('outcome="positive numbers or zero" takes spread_power= above 1 and below 2: only '
                                  "then can a value be exactly 0 (a compound Poisson-Gamma, statsmodels "
                                  f"Tweedie(var_power=)); 1.5 is the default; not {spread_power!r}.")
        return power
    return 2.0 if spread_power is None else float(spread_power)


def outcome_values(column, outcome, y):
    """Check the column explained for one of these outcomes; gives back y."""
    if outcome == TWEEDIE:
        if np.any(y < 0):
            raise SimplydataError(f'outcome="positive numbers or zero" needs numbers of 0 or more in "{column}"; '
                                  f"{int((y < 0).sum())} are below 0.")
        return y
    if outcome == LONG_TAIL:
        if np.any(y <= 0):
            raise SimplydataError(f'outcome="positive numbers with a long tail" needs numbers above 0 in "{column}"; '
                                  f"{int((y <= 0).sum())} are 0 or below. With exact zeros use "
                                  'outcome="positive numbers or zero".')
        return y
    if np.any(y < 0) or np.any(y != np.round(y)):
        raise SimplydataError(f'outcome="{outcome}" needs whole numbers of 0 or more in "{column}" (counts).')
    if len(y) and not y.any():
        raise SimplydataError(f'Every count in "{column}" is 0 in the rows used, so there is nothing to explain.')
    if outcome in (ABOVE_ZERO, ABOVE_ZERO_A_LOT) and np.any(y == 0):
        raise SimplydataError(f'outcome="{outcome}" is for counts that cannot be 0 (a row is there only when there '
                              f'was at least one, such as the days of a hospital stay); "{column}" has '
                              f"{int((y == 0).sum())} zeros. For counts that can be 0 use "
                              f'outcome="{"counts" if outcome == ABOVE_ZERO else "counts that vary a lot"}".')
    if outcome == ZEROS_ANY_SPREAD and not np.any(y == 0):
        raise SimplydataError(f'"{column}" has no zeros, so there are no zeros to model and outcome="{outcome}" does '
                              'not fit; use outcome="counts with any spread".')
    return y


# ---------------------------------------------------------------------------- the fits
def _quietly(fit):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with np.errstate(all="ignore"):
            return fit()


def _cov(robust):
    """The statsmodels fit options of robust_errors= on these models: {} (the usual errors), cov_type="HC0", or
    cov_type="cluster" with the group codes."""
    if not robust:
        return {}
    kind, codes = robust["kind"], robust.get("codes")
    return {"cov_type": "cluster", "cov_kwds": {"groups": codes}} if kind == "cluster" else {"cov_type": "HC0"}


def _z(level):
    """The normal quantile of a two-sided interval at level percent, as statsmodels conf_int(alpha=) uses it."""
    from scipy import stats

    return Z95 if level == 95 else float(stats.norm.ppf(0.5 + level / 200))


def _fit_glm(X, y, outcome, link, power, robust=None):
    import statsmodels.api as sm

    links = sm.families.links
    made = links.Power(power=link) if isinstance(link, float) else {
        None: links.Log, "inverse squared": links.InverseSquared, "inverse": links.InversePower,
        "identity": links.Identity}[link]()
    family = (sm.families.Tweedie(var_power=power, link=made) if outcome == TWEEDIE else
              sm.families.InverseGaussian(link=made))
    try:
        result = _quietly(lambda: sm.GLM(y, X, family=family).fit(method="IRLS", tol=1e-10, maxiter=100,
                                                                  scale="X2", **_cov(robust)))
    except (ValueError, np.linalg.LinAlgError):
        result = None
    if result is None or not result.converged or not np.all(np.isfinite(result.params)) or \
            not np.all(np.isfinite(result.bse)):
        shown = "" if link is None else f" with link={link!r}"
        raise SimplydataError(f'statsmodels GLM could not fit outcome="{outcome}"{shown} to these rows: its steps '
                              "did not settle, or left the range the link allows (R glm() stops here too, with "
                              '"no valid set of coefficients"). The default link="log" keeps every expected value '
                              "above 0.")
    return result


def _fit_discrete(make, robust=None):
    """A statsmodels count model, fitted as the other count models of explain(): BFGS, then Newton from there (with
    robust_errors=, the Newton fit carries statsmodels cov_type=)."""
    model = make()
    first = _quietly(lambda: model.fit(method="bfgs", maxiter=5000, gtol=1e-10, disp=0))
    result = _quietly(lambda: model.fit(start_params=first.params, method="newton", maxiter=200, disp=0,
                                        **_cov(robust)))
    good = bool(result.mle_retvals.get("converged", False)) and np.all(np.isfinite(result.params)) and \
        np.all(np.isfinite(result.bse))
    if not good:
        raise SimplydataError(f"statsmodels {type(model).__name__} did not converge on these rows (its "
                              "maximum-likelihood steps did not settle), so no effects are given. Fewer columns in "
                              "using=, or a simpler outcome=, may fit.")
    return result


# ---------------------------------------------------------------------------- words
def _who(model, j):
    from .models_more import _who

    return _who(model, j)


def _scale_words(link, column):
    if isinstance(link, float):
        return f'the expected "{column}" to the power {link:g}'
    return {"inverse squared": f'1 / the expected "{column}" squared', "inverse": f'1 / the expected "{column}"',
            "identity": f'the expected "{column}"'}[link]


def _sentence(model, j, b, se, p, thing, link=None, column=None, level=95):
    """One effect in words, its interval (95 % unless interval=) and p-value (p from z, or from t for the GLM
    families)."""
    low, high = b - _z(level) * se, b + _z(level) * se
    who, numeric = _who(model, j)
    clause = _p_clause(p, "it truly made no difference")
    if link is not None:
        interval = f"{level:g} % CI {_num(low)} to {_num(high)}"
        scale = _scale_words(link, column)
        return f"  {who}{'' if numeric else ':'} changes {scale} by {_num(b)} ({interval}); {clause}."
    ratio, low, high = (math.exp(min(v, 709)) for v in (b, low, high))
    interval = f"{level:g} % CI {_num(low)} to {_num(high)}"
    if numeric:
        return f"  {who} multiplies {thing} by {_num(ratio)} ({interval}); {clause}."
    if numeric is False:
        verb = "are" if thing.startswith("the odds") else "is"
        return f"  {who}: {thing} {verb} {_num(ratio)} times as high ({interval}); {clause}."
    return (f"  {who}: {_num(ratio)} ({interval}), how many times the effect of one is multiplied by the other; "
            f"{clause}.")


def _effect_name(link, effect):
    if link is None:
        return effect
    return f"estimate ({'power ' + format(link, 'g') if isinstance(link, float) else link} scale)"


def _rows(model, beta, se, effect, link, df=None, start=0, extra=None, level=95):
    """The result rows, as explain()'s other outcomes give them: one per term, with its interval and test."""
    from scipy import stats

    rows = []
    z, low_name, high_name = _z(level), f"{level:g} % CI low", f"{level:g} % CI high"
    for j in range(start, len(model["labels"])):
        b, s = float(beta[j - start]), float(se[j - start])
        statistic = b / s if s > 0 else math.nan
        p = float(2 * (stats.t.sf(abs(statistic), df) if df is not None else stats.norm.sf(abs(statistic))))
        row = dict(extra or {})
        row["term"] = model["labels"][j]
        name = _effect_name(link, effect)
        if link is None:
            row.update({name: math.exp(b) if b < 709 else math.inf, low_name: math.exp(min(b - z * s, 709)),
                        high_name: math.exp(min(b + z * s, 709)), f"log {name}": b})
        else:
            row.update({name: b, low_name: b - z * s, high_name: b + z * s})
        row.update({"standard error": s, "statistic name": "t" if df is not None else "z", "statistic": statistic,
                    "degrees of freedom": float(df) if df is not None else math.nan, "p-value": p})
        rows.append(row)
    return rows


def _p_values(beta, se, df=None):
    from scipy import stats

    z = np.asarray(beta, dtype=float) / np.asarray(se, dtype=float)
    return 2 * (stats.t.sf(np.abs(z), df) if df is not None else stats.norm.sf(np.abs(z)))


def _print_block(model, beta, se, thing, link=None, df=None, column=None, start=0, level=95):
    p = _p_values(beta, se, df)
    for j in range(max(start, 1), len(model["labels"])):
        print(_sentence(model, j, beta[j - start], se[j - start], p[j - start], thing, link, column, level))


def _robust_line(robust, name):
    """What explain() says of robust_errors= on these models (statsmodels cov_type=, its own sandwich)."""
    if not robust:
        return ""
    if robust["kind"] == "cluster":
        return (f' Instead of the usual standard errors: errors that allow rows of the same "{robust["column"]}" to '
                f'be alike ({robust["groups"]} groups; statsmodels {name}.fit(cov_type="cluster"), the sandwich with '
                "its small-sample correction). The effects themselves do not change.")
    return (f' Instead of the usual standard errors: robust (sandwich) errors, statsmodels {name}.fit(cov_type="HC0"), '
            "the sandwich statsmodels has for maximum-likelihood models (asked for HC1, HC2 or HC3 it gives these "
            "same numbers). The effects themselves do not change.")


# ---------------------------------------------------------------------------- explain()
def explain_family(model, outcome, formula, variables, column):
    """Fit and print one model for an outcome of FAMILY_OUTCOMES (or NB-P); gives back the result rows."""
    from .models_more import AS_IF_ZERO, fit_line

    options = model["family"]
    X, y, n = model["X"], model["y"], model["n"]
    exposure, time = options.get("exposure"), options.get("time")
    k = X.shape[1]
    robust, level = options.get("robust"), options.get("level", 95)
    wald = f"Wald {level:g} % intervals"
    offset = f", offset = log({time})" if time else ""
    per_time = f' (with time="{time}": the count per 1 of "{time}")' if time else ""
    if outcome in (TWEEDIE, LONG_TAIL):
        link, power = options.get("link"), options.get("power")
        result = _fit_glm(X, y, outcome, link, power, robust)
        beta, se, df = np.asarray(result.params), np.asarray(result.bse), n - k
        zeros = f", {int((y == 0).sum())} of them 0" if outcome == TWEEDIE else ""
        what = "ratio of averages" if link is None else f"effect ({_effect_name(link, 'estimate')[10:-1]})"
        print(f'Explaining "{column}" from {variables} ({n} rows{zeros}). Each {what} below holds the other columns '
              "fixed:")
        _print_block(model, beta, se, f'the expected "{column}"', link, df, column, level=level)
        dispersion = float(result.scale)
        if outcome == TWEEDIE:
            r_link = "0" if link is None else f"{link:g}"
            how = "the log link" if link is None else f"a power link (the expected value to the power {link:g})"
            print(f"Spread power {power:g} (spread_power={power:g}{', the default' if options.get('spread') is None else ''}"
                  f"): the spread grows as the average to the power {power:g}; between 1 and 2 a value can be "
                  "exactly 0 (a Poisson number of Gamma amounts).")
            print(f"Method: Tweedie regression with {how} for amounts that are often exactly 0, otherwise positive, as "
                  f"R glm({formula}, family = statmod::tweedie(var.power = {power:g}, link.power = {r_link})) "
                  f"(statsmodels GLM, family Tweedie(var_power={power:g})): dispersion {_num(dispersion)} (Pearson); "
                  f"t-tests as R summary(), {wald} as R confint.default(level =)." + _robust_line(robust, "GLM"))
            print(f"How well it fits: deviance {_num(float(result.deviance))} on {df} degrees of freedom. A Tweedie "
                  "model's likelihood has no closed form, so R glm() gives no AIC for it (NA) and none is printed.")
        else:
            from statsmodels.tools import eval_measures as measures

            mu = np.asarray(result.fittedvalues, dtype=float)
            llf = float(result.family.loglike(y, mu, scale=float(result.deviance) / n))  # as R logLik()
            fit = {"aic": float(measures.aic(llf, n, k + 1)), "bic": float(measures.bic(llf, n, k + 1))}
            how = ("a log link: each effect multiplies the average" if link is None else
                   f"the {link} link: each effect adds on that scale")
            print(f"Method: inverse Gaussian regression with {how}, for positive numbers with a longer tail than "
                  f'Gamma (outcome="positive numbers"), as R glm({formula}, family = inverse.gaussian(link = '
                  f'"{R_LINK[link or "log"]}")) (statsmodels GLM, family InverseGaussian): dispersion '
                  f"{_num(dispersion)} (Pearson); t-tests as R summary(), {wald} as R confint.default(level =)."
                  + _robust_line(robust, "GLM"))
            print(fit_line(fit, method="the log-likelihood with the dispersion taken as deviance / n (one more value), "
                                      "as R logLik()"))
        return _rows(model, beta, se, "ratio of averages", link, df, level=level)
    from statsmodels.discrete import count_model, discrete_model, truncated_model

    power = options.get("power")
    if outcome == ZEROS_ANY_SPREAD:
        zero_model = model.get("zero_model") or model
        Z = zero_model["X"]
        result = _fit_discrete(lambda: count_model.ZeroInflatedGeneralizedPoisson(
            y, X, exog_infl=Z, exposure=exposure, inflation="logit", p=1), robust)
        params, bse = np.asarray(result.params), np.asarray(result.bse)
        m = Z.shape[1]
        zero_beta, zero_se = params[:m], bse[:m]
        beta, se, alpha = params[m:m + k], bse[m:m + k], float(params[-1])
        zeros = int((y == 0).sum())
        zero_names = _list_words(f'"{v}"' for v in zero_model["variables"])
        print(f'Explaining "{column}" from {variables} ({n} rows, {zeros} of them 0). A 0 can come two ways: an '
              "extra zero (where it could not happen at all) or a count that happened to be 0, so the model has "
              "two parts:")
        print(f"How many, where it can happen (the count part{per_time}; each rate ratio holds the other columns "
              "fixed):")
        _print_block(model, beta, se, f'the rate (the count per 1 of "{time}")' if time else "the expected count",
                     level=level)
        print(f"Extra zeros (the zero part, from {zero_names}; odds of being an extra zero):")
        _print_block(zero_model, zero_beta, zero_se, "the odds of an extra zero", level=level)
        print(_alpha_line(alpha, None, float(bse[-1]), level))
        same = "" if model.get("zero_model") is not None else " (the same columns in both parts)"
        zero_formula = (" | " + " + ".join(model["zero_pieces"])) if model.get("zero_model") is not None else ""
        print(f"Method: zero-inflated generalised Poisson regression ({formula}{zero_formula}{same}), statsmodels "
              f"ZeroInflatedGeneralizedPoisson(p=1, inflation=\"logit\"{', exposure=' + time if time else ''}): the "
              'generalised Poisson of outcome="counts with any spread" with a logistic extra-zeros part '
              f"(statsmodels' own default is p=2). {wald} and z-tests." + _robust_line(robust,
                                                                                "ZeroInflatedGeneralizedPoisson"))
        print(fit_line({"aic": float(result.aic), "bic": float(result.bic), "pseudo": float(result.prsquared)},
                       "mcfadden"))
        from .models_more import _rows as part_rows

        return (part_rows(model, beta, se, "ratio", 0, {"part": "count"}, level)
                + part_rows(zero_model, zero_beta, zero_se, "ratio", 0, {"part": "extra zeros"}, level))
    if outcome == ANY_SPREAD:
        result = _fit_discrete(lambda: discrete_model.GeneralizedPoisson(y, X, p=1, exposure=exposure), robust)
        method = (f"generalised Poisson regression, statsmodels GeneralizedPoisson(p=1{', exposure=' + time if time else ''}) "
                  f"for {formula}{offset}: the spread is the average times (1 + alpha) squared, so the counts may "
                  "vary less than Poisson allows (alpha below 0) or more (above 0); the same estimates as R "
                  "VGAM::vglm(family = genpoisson1), whose standard errors use the expected information and differ "
                  "a little")
        thing = "the expected count"
    elif outcome == NB_P:
        result = _fit_discrete(lambda: discrete_model.NegativeBinomialP(y, X, p=power, exposure=exposure), robust)
        named = " (NB1)" if power == 1 else ""
        method = (f"negative binomial regression with spread_power={power:g}{named}, statsmodels "
                  f"NegativeBinomialP(p={power:g}{', exposure=' + time if time else ''}) for {formula}{offset}: the "
                  f"spread is the average + alpha times the average to the power {power:g} (spread_power=2, the "
                  "default, is R MASS::glm.nb())")
        thing = "the expected count"
    else:
        if outcome == ABOVE_ZERO:
            result = _fit_discrete(lambda: truncated_model.TruncatedLFPoisson(y, X, exposure=exposure, truncation=0),
                                   robust)
            method = (f"zero-truncated Poisson regression, statsmodels TruncatedLFPoisson(truncation=0"
                      f"{', exposure=' + time if time else ''}) for {formula}{offset}, as R VGAM::vglm(family = "
                      "pospoisson)")
        else:
            result = _fit_discrete(lambda: truncated_model.TruncatedLFNegativeBinomialP(
                y, X, exposure=exposure, truncation=0, p=2), robust)
            method = (f"zero-truncated negative binomial regression, statsmodels TruncatedLFNegativeBinomialP("
                      f"truncation=0, p=2{', exposure=' + time if time else ''}) for {formula}{offset}; the same "
                      "estimates as R VGAM::vglm(family = posnegbinomial), whose standard errors use the expected "
                      "information and differ a little")
        thing = AS_IF_ZERO
    if time:
        above = ", as if 0 could happen" if thing == AS_IF_ZERO else ""
        thing = f'the rate (the count per 1 of "{time}"{above})'
    params, bse = np.asarray(result.params), np.asarray(result.bse)
    beta, se = params[:k], bse[:k]
    print(f'Explaining "{column}" from {variables} ({n} rows{per_time}). Each rate ratio below holds the other '
          "columns fixed:")
    _print_block(model, beta, se, thing, level=level)
    if len(params) > k:
        print(_alpha_line(float(params[-1]), None if outcome == ANY_SPREAD else 2.0 if outcome == ABOVE_ZERO_A_LOT
                          else power, float(bse[-1]), level))
    name = type(result.model).__name__
    print(f"Method: {method}. {wald} and z-tests." + _robust_line(robust, name))
    print(fit_line({"aic": float(result.aic), "bic": float(result.bic), "pseudo": float(result.prsquared)},
                   "mcfadden"))
    return _rows(model, beta, se, "rate ratio", None, level=level)


def _alpha_line(alpha, power, se=None, level=95):
    if power is None:  # generalised Poisson: more or less spread only when alpha's Wald interval leaves 0 out
        if se is None or not np.isfinite(se):
            return (f"Alpha {_num(alpha)} (below 0 less spread than Poisson allows, above 0 more; 0 is Poisson): no "
                    "interval, as its standard error could not be worked out, so this does not say which.")
        z = _z(level)
        low, high = alpha - z * se, alpha + z * se
        way = ("the counts vary less than Poisson allows" if high < 0 else
               "the counts vary more than Poisson allows" if low > 0 else
               "no clear sign that the counts vary more or less than Poisson allows")
        return (f"Alpha {_num(alpha)} ({level:g} % CI {_num(low)} to {_num(high)}): {way} (below 0 less, above 0 "
                "more; 0 is Poisson).")
    return (f"Alpha {_num(alpha)}: how much the counts vary beyond Poisson (0 is Poisson; the spread is the average + "
            f"alpha times the average to the power {power:g}).")


# ---------------------------------------------------------------------------- matched_by= with counts and groups
def explain_matched(words, model, matched_by, pieces, outcome, groups_of_outcome=None):
    """Conditional Poisson (outcome="counts") or conditional multinomial logit (outcome="groups") for rows matched
    in sets: statsmodels ConditionalPoisson and ConditionalMNLogit. model holds the checked model matrix (no
    intercept: each set is compared only with itself) and the sets."""
    import narwhals as nw
    from scipy import stats
    from statsmodels.discrete.conditional_models import ConditionalMNLogit, ConditionalPoisson
    from statsmodels.tools import eval_measures as measures

    from .models import _r_name

    X, y, sets, column = model["X"], model["y"], model["sets"], model["column"]
    n, k = len(y), X.shape[1]
    count = len(set(sets.tolist()))
    variables = _list_words(f'"{v}"' for v in model["variables"])
    formula = f"{_r_name(column)} ~ " + " + ".join(pieces)
    if outcome == "counts":
        result = _conditional_fit(ConditionalPoisson(y, X, groups=sets), "newton", n, matched_by, sets)
        beta, se = np.asarray(result.params), np.asarray(result.bse)
        p = _p_values(beta, se)
        print(f'Explaining "{column}" from {variables} within {count} matched sets of "{matched_by}" ({n} rows). Each '
              "rate ratio below compares rows of the same set and holds the other columns fixed:")
        for j in range(k):
            print(words._term_sentence(model, j, beta[j], beta[j] - Z95 * se[j], beta[j] + Z95 * se[j], p[j]))
        null = float(result.model.loglike(np.zeros(k)))
        print(f"Method: conditional Poisson regression, statsmodels ConditionalPoisson (the counts of each set "
              f"conditioned on their total); the same effects as R glm({formula} + factor({_r_name(matched_by)}), "
              "family = poisson), which gives each set its own level. Each set is compared only with itself, so "
              "there is no intercept, and a column that does not change within sets cannot be estimated. Wald 95 % "
              "intervals and z-tests.")
        change = 2 * (float(result.llf) - null)
        whole = float(stats.chi2.sf(change, k))
        print(f"The model as a whole (likelihood-ratio chi-square = {_num(change)}, df = {k}): "
              f"{_p_clause(whole, 'none of the columns truly mattered')}.")
        aic = float(measures.aic(float(result.llf), n, k))
        print(f"How well it fits: AIC {_num(aic)} of the conditional likelihood: smaller is better, but only to "
              "compare models of the same rows and sets.\nMethod: AIC = -2 log-likelihood + 2 x the number of "
              "effects, statsmodels eval_measures.aic().")
        coef = dict(beta=beta, se=se, stat=beta / se, p=p, low=beta - Z95 * se, high=beta + Z95 * se, name="z",
                    df=np.full(k, math.nan))
        return words._term_table(model, coef, [])
    from .models_more import _rows as group_rows
    from .models_more import _sentence as group_sentence

    largest = max(int((sets == s).sum()) for s in dict.fromkeys(sets.tolist()))
    if largest > MNLOGIT_SET_LIMIT:
        raise SimplydataError(f'A set of "{matched_by}" has {largest} rows. statsmodels ConditionalMNLogit goes through '
                              f"every ordering of the rows of each set ({largest}! of them here), which takes too long "
                              f"and too much memory above {MNLOGIT_SET_LIMIT} rows a set. Use smaller sets, or "
                              'outcome="groups" without matched_by= (statsmodels MNLogit).')
    result = _conditional_fit(ConditionalMNLogit(y, X, groups=sets), "bfgs", n, matched_by, sets)
    beta, se = np.asarray(result.params, dtype=float), np.asarray(result.bse, dtype=float)  # k x (groups - 1)
    base = groups_of_outcome[0]
    print(f'Explaining which "{column}" a row is in ({_list_words(groups_of_outcome)}) from {variables} within '
          f'{count} matched sets of "{matched_by}" ({n} rows). Each group is compared with "{base}" (the baseline), '
          "within the same set; each odds ratio holds the other columns fixed.")
    rows = []
    shifted = dict(model, labels=["(none)"] + list(model["labels"]), parts_of=[()] + list(model["parts_of"]))
    for g, name in enumerate(groups_of_outcome[1:]):
        print(f'Being "{name}" rather than "{base}":')
        for j in range(k):
            print(group_sentence(shifted, j + 1, beta[j, g], se[j, g], f'the odds of "{name}" rather than "{base}"')[0])
        rows += group_rows(shifted, beta[:, g], se[:, g], "odds ratio", 1, {"group": name})
    print(f"Method: conditional multinomial logistic regression, statsmodels ConditionalMNLogit (groups= the sets of "
          f'"{matched_by}"): each set is compared only with itself, so there is no intercept, and a column that does '
          "not change within sets cannot be estimated. Wald 95 % intervals and z-tests.")
    aic = float(measures.aic(float(result.llf), n, beta.size))
    print(f"How well it fits: AIC {_num(aic)} of the conditional likelihood: smaller is better, but only to compare "
          "models of the same rows and sets.\nMethod: AIC = -2 log-likelihood + 2 x the number of effects, "
          "statsmodels eval_measures.aic().")
    keys = list(dict.fromkeys(key for row in rows for key in row))
    data = {key: [row.get(key, math.nan) if key not in ("term", "group") else row.get(key) for row in rows]
            for key in keys}
    return words._new_table(nw.from_dict(data, backend=words._frame.implementation))


def _conditional_fit(model, method, n, matched_by, sets):
    """statsmodels' conditional model fitted (its fit() keeps no convergence flag): refused unless its own score is
    0 at the answer, to the precision of SciPy's BFGS stopping rule (the largest gradient of -loglike / n under 1e-5)."""
    if method == "bfgs":  # ConditionalMNLogit: zeros to start (its own default start is random), as ConditionalLogit
        start = np.zeros(model.exog.shape[1] * (model.k_cat - 1))
        result = _quietly(lambda: model.fit(start_params=start, method=method, maxiter=5000, disp=0))
    else:
        result = _quietly(lambda: model.fit(method=method, maxiter=200, disp=0))
    if result.normalized_cov_params is None:  # statsmodels could not invert its Hessian: result.bse would raise
        sizes = [int((sets == s).sum()) for s in dict.fromkeys(sets.tolist())]
        raise SimplydataValueError(
            f"statsmodels {type(model).__name__} fitted these rows but cannot give the standard errors of the effects: "
            f'the sets of "{matched_by}" are too small to pin them down ({len(sizes)} sets, the largest has '
            f"{max(sizes)} rows). Often a column then tells the groups apart perfectly within each set.\n"
            f'Use more sets or more rows in each set of "{matched_by}", or fewer columns in using=.')
    params = np.asarray(result.params, dtype=float)
    score = np.asarray(model.score(params.ravel() if params.ndim > 1 else params), dtype=float)
    if not (np.all(np.isfinite(params)) and np.all(np.isfinite(np.asarray(result.bse, dtype=float)))
            and np.max(np.abs(score)) / n < 1e-5):
        raise SimplydataError(f"statsmodels {type(model).__name__} did not converge on these rows (its steps did not "
                              "reach the top of the likelihood), so no effects are given. Fewer columns in using= may "
                              "fit.")
    return result


def useful_sets(y, sets):
    """Sets whose outcome changes within the set (statsmodels ConditionalPoisson and ConditionalMNLogit drop the
    others: they add nothing to the conditional likelihood)."""
    keep = np.zeros(len(y), dtype=bool)
    for s in dict.fromkeys(sets.tolist()):
        here = sets == s
        if len(set(y[here].tolist())) > 1:
            keep |= here
    return keep


__all__ = ["FAMILY_OUTCOMES", "FAMILY_COUNTS", "FAMILY_OPTIONS", "route", "read_link", "read_power",
           "outcome_values", "explain_family", "explain_matched", "useful_sets", "_label"]
