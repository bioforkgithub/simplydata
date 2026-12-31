"""Models that explain one column from several others. They never change the table
(except add_predicted_column, which adds one column and can be undone).

table.explain("marks", using=["hours", "breakfast"]) fits one model and prints, for each
column used, how big its effect is, with a 95 % confidence interval and a p-value in plain
words. It gives back a table with one row per term (the model-level values are printed).

Choices (the same defaults as R, so results can be checked there):

* using=: column names. A column of numbers gets a slope. A text (or True/False) column is a
  group column: each group is compared with the first group in sorted order (or in the order
  turn_into_categories gave), the baseline (dummy coding, as R treatment contrasts).
  "hours * breakfast" means both columns and their interaction, as in an R formula;
  "hours : breakfast" means the interaction only. The
  coding of a group column inside an interaction follows R's rule (full coding when the rest
  of the term is not in the model), so the columns are the same as R model.matrix().
* outcome="numbers": linear model by least squares (R lm()), t-based 95 % intervals,
  R squared, adjusted R squared and the overall F test (R summary.lm()).
* outcome="yes or no": logistic regression (R glm(family = binomial)), fitted by iteratively
  reweighted least squares. Odds ratios with 95 % Wald intervals (R confint.default()) and
  Wald z p-values (R summary.glm()). The model as a whole: likelihood-ratio test against the
  model with no columns.
* outcome="counts": Poisson regression (R glm(family = poisson)), rate ratios. When the
  residual deviance is more than 1.5 times its degrees of freedom a note says the counts
  vary more than Poisson allows and suggests outcome="counts (overdispersed)": quasi-Poisson
  (R glm(family = quasipoisson)), the same rate ratios with standard errors scaled by the
  Pearson dispersion, t-based p-values as R summary.glm(), Wald intervals as
  R confint.default(). simplydata never switches by itself. outcome="counts that vary a lot":
  negative binomial, as R MASS::glm.nb(): theta by maximum likelihood (statsmodels
  NegativeBinomial), then the GLM with theta held for the standard errors, as glm.nb reports
  them. outcome="positive numbers": Gamma GLM with a log link (R glm(family = Gamma(link =
  "log"))), t-tests and the Pearson dispersion as R summary.glm(). time= adds log(time) as an
  offset (rates); out_of= fits successes out of trials (R cbind(yes, no)).
* Group columns with 3 or more groups (and interactions with them) also get one test for the
  whole column, as R drop1(): an F test for least squares and quasi-Poisson
  (drop1(test = "F")), a likelihood-ratio chi-square test for logistic and Poisson models
  (drop1(test = "Chisq")). Like drop1(), a column that is also part of an interaction is not
  tested alone. (This equals car::Anova() type II when there are no interactions.)
* grouped_by="school": linear mixed model with a random intercept for each group, fitted by
  REML (R lme4::lmer(REML = TRUE)): statsmodels MixedLM finds the two variances, and the fixed
  effects and their standard errors follow by generalised least squares, as lme4 fixef() and
  vcov(). P-values are Wald z-tests and intervals Wald intervals
  (R confint(method = "Wald")); R lmerTest gives Satterthwaite
  t-tests instead, which give slightly larger p-values when there are few groups. Group
  columns with 3 or more groups get a Wald chi-square test. The share of the differences
  that lies between the groups is the intraclass correlation (ICC). With outcome="yes or no"
  or "counts", grouped_by= fits a generalised linear mixed model with R lme4::glmer() itself
  (Laplace approximation; simplydata[r] and R), odds or rate ratios with Wald intervals.
* empty_cells="multiple imputation": empty cells in number columns are filled in 20 times by
  chained equations with predictive mean matching (statsmodels MICEData, 5 donors as R
  mice()), the model is fitted to each filled-in table, and the results are pooled with
  Rubin's rules, with the Barnard-Rubin degrees of freedom (as R mice::pool()). The filling
  is random: with_seed= fixes it.

How well it fits (two lines at the end: the numbers in plain words, then a Method line with the R
calls): AIC and BIC as R AIC() and BIC(), with R squared for least
squares, McFadden's pseudo R squared (1 - log-likelihood / that of the model with no columns, as R
performance::r2_mcfadden()) for yes or no, counts and negative binomial, and Nakagawa's R squared
(marginal and conditional, R performance::r2_nakagawa() itself, needs R) for mixed models.

Notes, never silent switches: residuals not bell-shaped (least squares), strongly linked
columns (variance inflation factor above 5), too few rows (or too few yes/no events) per
effect, complete separation (logistic), overdispersion (Poisson, and yes/no out of tries), an odds
ratio when yes is common (more than 10 % of the rows).

The options added in S3a (weights=, matched_by=, show=, test_method=, giving_outliers_less_weight=,
with_knots=, interval_by=, p_value_by="likelihood ratio", crossed_with=, zero_part_using= and the
outcomes "yes or no (overdispersed)", "counts with many zeros that vary a lot" and "counts in two
steps") are described in table/models_extra.py and table/models_more.py.
"""

from __future__ import annotations

from .._typing import _Same

import contextlib
import io
import itertools
import math
import warnings

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, column_error, friendly
from .._errors import SimplydataTypeError, SimplydataValueError
from .models_families import FAMILY_COUNTS, FAMILY_OUTCOMES
from .models_more import MORE_OUTCOMES, ZERO_OUTCOMES, all_the_same, interval_words
from .stat_tests import (_label, _labels_apart, _list_words, _lost_groups_note, _no_infinite, _num, _shape_notes, _skipped_note,
                         _spreads, _whole)
from .summaries import _p_clause, _p_shown

OUTCOMES = ("numbers", "yes or no", "counts", "counts (overdispersed)", "counts that vary a lot", "positive numbers")
COUNT_OUTCOMES = ("counts", "counts (overdispersed)", "counts that vary a lot")
OUTCOMES = OUTCOMES + ("yes or no (overdispersed)", "ordered groups", "groups", "shares", "counts with many zeros",
                       "counts with many zeros that vary a lot", "counts in two steps",
                       "counts in two steps that vary a lot") + FAMILY_OUTCOMES
COUNT_OUTCOMES = COUNT_OUTCOMES + FAMILY_COUNTS  # time= (statsmodels batch 4: exposure= of the count models)
# marks a column of a natural spline (with_knots=) in the parts of a model column
CURVE = "\x00curve"
# outcomes only explain() fits (not add_predicted_column)
EXPLAIN_ONLY = ("yes or no (overdispersed)",)
OUTCOME_SPELLINGS = {"hurdle": "counts in two steps", "hurdle that vary a lot": "counts in two steps that vary a lot",
                     "two steps": "counts in two steps", "quasibinomial": "yes or no (overdispersed)",
                     "quasi-binomial": "yes or no (overdispersed)"}
# link=: the first link of each outcome is the default (R's default for that family)
LINKS = {"yes or no": ("logit", "probit", "cloglog", "cauchit", "log-log", "log of one minus"),
         "counts": ("log", "identity", "sqrt"), "positive numbers": ("log", "inverse", "identity"),
         "counts that vary a lot": ("log", "negative binomial")}
# the links of statsmodels batch 4 (4.3, approved by Manish 2026-12-03): statsmodels links.Cauchy, LogLog, LogC and
# NegativeBinomial; fitted by statsmodels only (not with grouped_by=, robust_errors= or interval_by="profile")
BATCH4_LINKS = ("cauchit", "log-log", "log of one minus", "negative binomial")
EMPTY_CELLS = ("leave out", "multiple imputation")
# options for grouped_by=: p-values of a mixed model, the kind of effects, the correlation within groups (GEE)
P_VALUE_BY = {"wald": "wald", "wald z": "wald", "z": "wald", "satterthwaite": "satterthwaite",
              "few groups": "satterthwaite", "likelihood ratio": "likelihood ratio",
              # book gaps, batch E1 (M06): Kenward-Roger, R lmerTest with pbkrtest
              "kenward-roger": "kenward-roger", "kenward roger": "kenward-roger", "kr": "kenward-roger",
              "few groups, adjusted errors": "kenward-roger",
              "likelihood-ratio": "likelihood ratio", "lr": "likelihood ratio", "lrt": "likelihood ratio"}
# the lmerTest ddf = of each p_value_by= value (explain(grouped_by=))
DDF = {"satterthwaite": "Satterthwaite", "kenward-roger": "Kenward-Roger"}
# above this many rows, p_value_by="kenward-roger" gets a note: pbkrtest works with a rows-by-rows matrix (owner decision
# 4 of the batch E design, 2026-12-20: a note, not a stop; emmeans switches Kenward-Roger off above 3000, pbkrtest.limit)
KENWARD_ROGER_NOTE_ROWS = 3000
# robust_errors= kinds of sandwich errors (statsmodels cov_type=, R sandwich::vcovHC(type = )); True is "HC3"
ROBUST_KINDS = ("HC0", "HC1", "HC2", "HC3")
# robust_errors="in time order" (statsmodels batch 2, 2.8): Newey-West errors; the same phrase as within_groups=
IN_TIME_ORDER = ("in time order", "newey-west", "newey west", "hac")
EFFECTS = ("for the average group", "for the whole population")
EFFECT_SPELLINGS = {"average group": "for the average group", "mixed": "for the average group",
                    "whole population": "for the whole population", "population": "for the whole population",
                    "gee": "for the whole population"}
WITHIN_GROUPS = {"alike": "exchangeable", "in time order": "ar1", "independent": "independence",
                 # statsmodels batch 7 (approved by Manish 2026-12-03, 7.1 and 7.2): statsmodels Unstructured and
                 # Stationary, the rows of each group in table order
                 "each pair its own": "unstructured", "by gap in time": "stationary"}
WITHIN_SPELLINGS = {"exchangeable": "alike", "ar1": "in time order", "ar-1": "in time order",
                    "independence": "independent", "unstructured": "each pair its own",
                    "stationary": "by gap in time"}


def _other_effects(effects) -> bool:
    """effects= given as anything but the default (a mixed model), in any of its spellings."""
    text = effects.strip().lower() if isinstance(effects, str) else effects
    return EFFECT_SPELLINGS.get(text, text) != EFFECTS[0]


# the structures fitted by statsmodels only (statsmodels batch 7): not R geepack, so not with out_of=
STATSMODELS_ONLY_STRUCTURES = ("unstructured", "stationary", "nested")
IMPUTATIONS = 20  # filled-in tables for multiple imputation
PMM_DONORS = 5  # as R mice() predictive mean matching
BURN_IN, BETWEEN = 10, 3  # imputation cycles before the first filled-in table, and between tables
VIF_LIMIT = 5.0
ROWS_PER_EFFECT = 10
OVERDISPERSION = 1.5
COMMON_YES_SHARE = 0.10  # above this share of yes, the odds ratio note (S3a-L6)
Z95 = 1.959963984540054
# explain(interval=) on a path whose interval is not set by it (it keeps its parent's 95 % or has none)
_EXPLAIN_LEVEL_FIXED = "interval= sets the level of the Wald, profile and bootstrap intervals of the usual models; {} " \
                       "gives its intervals at 95 % here"
YES_NO_PAIRS = (("yes", "no"), ("true", "false"), ("1", "0"), ("1.0", "0.0"), ("y", "n"))
EXAMPLE = 'with sdata.get_example("school"): table.explain("marks", using=["hours", "breakfast"])'
INTERCEPT = "(intercept)"
KINDS = {"numbers": "lm", "yes or no": "binomial", "counts": "poisson", "counts (overdispersed)": "quasipoisson",
         "counts that vary a lot": "negbin", "positive numbers": "gamma", "yes or no (overdispersed)": "quasibinomial"}
RATIO_WORDS = {"yes or no": "odds ratio", "counts": "rate ratio", "counts (overdispersed)": "rate ratio",
               "counts that vary a lot": "rate ratio", "positive numbers": "ratio of averages",
               "yes or no (overdispersed)": "odds ratio"}
# the kinds of model that a GLM refit (drop1, the bootstrap) fits with statsmodels GLM, and their family
GLM_FAMILY = {"binomial": "binomial", "poisson": "poisson", "quasipoisson": "poisson", "negbin": "negbin",
              "gamma": "gamma", "quasibinomial": "binomial", "logbinomial": "binomial", "riskratio": "poisson"}


def _exp(x) -> float:
    """exp() that gives infinity instead of an error for a huge value (complete separation)."""
    return math.exp(x) if x < 709 or math.isnan(x) else math.inf


def _missing(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def _sort_key(value):
    return (str(type(value)), value)


def category_order(table, name):
    """The order turn_into_categories gave a column (pandas Categorical, Polars Enum), or None for other columns."""
    native = table._frame.to_native()
    try:
        if table._frame.implementation.is_polars():
            kind = native.schema[name]
            categories = getattr(kind, "categories", None)
            return None if categories is None else list(categories.to_list() if hasattr(categories, "to_list")
                                                        else categories)
        column = native[name]
        if str(column.dtype) == "category":
            return list(column.cat.categories)
    except (AttributeError, KeyError, TypeError):
        return None
    return None


def _lost_levels(variables, raw, kinds, keep) -> None:
    """Names the groups of a group column of using= that the skipped rows took away whole."""
    if not keep.all():
        for name in variables:
            if kinds[name] == "group":
                _lost_groups_note(name, raw[name].tolist(), raw[name][keep].tolist())


def _no_end(X, fitted) -> bool:
    """Whether a model with a log link has an effect without an end (a group whose counts are all 0): rows predicted as
    0, and the other rows alone do not settle every effect. A steep effect that the other rows do settle is fine."""
    away = np.asarray(fitted, dtype=float) < 1e-8
    return bool(away.any() and np.linalg.matrix_rank(X[~away]) < X.shape[1])


def _meeting(model, grouped_by, crossed) -> str:
    """That each group meets several groups of the other column, or that none does (one column inside the other)."""
    if len(set(zip(model["groups"].tolist(), model["grouping"]["crossed_groups"].tolist()))) == len(set(model["groups"])):
        return f'each "{grouped_by}" group meets only one "{crossed}" group, so the two are not crossed'
    return f'crossed: each "{grouped_by}" group meets several "{crossed}" groups'


def _one_grouping(groups, grouped_by, second) -> str:
    """The sentence for two groupings that are one and the same, up to the sum of their variances."""
    return (f'{groups} groups in "{grouped_by}", and each goes with only one "{second}" group, so the data cannot split the '
            f'variance between "{grouped_by}" and "{second}": only its sum is known,')


def _split_unknown(model) -> bool:
    """Whether the two groupings of a mixed model are one and the same (each group of one goes with one group of the other):
    the data then fix only the sum of the two variances."""
    grouping = model.get("grouping") or {}
    second = grouping.get("inner_groups") if grouping.get("inner") else grouping.get("crossed_groups")
    if second is None:
        return False
    first, second = model["groups"].tolist(), second.tolist()
    if grouping.get("inner"):  # numbered within each outer group
        second = list(zip(first, second))
    return len(set(zip(first, second))) == len(set(first)) == len(set(second))


def _no_variance_note(model, grouped_by) -> str | None:
    """The note for a variance of about 0 between groups: only the groups it is true of are named, and only when it is
    true of all of them is the model the same as without them. Own slopes have their own note, see _print_slopes()."""
    fit, grouping = model["fit"], model.get("grouping") or {}
    if grouping.get("slopes") or (model["kind"] == "glmm" and not fit["singular"]):
        return None
    inner, crossed = grouping.get("inner"), grouping.get("crossed")
    parts = [(f'the groups in "{grouped_by}"', fit["between"])]
    if inner:
        parts.append((f'the "{inner}" groups inside the "{grouped_by}" groups', fit["inner"]))
    if crossed:
        parts.append((f'the groups in "{crossed}"', fit["crossed"]))
    if _split_unknown(model):  # how the two share the variance says nothing
        parts = [(" and ".join(name for name, _ in parts), sum(variance for _, variance in parts))]
    about_0 = 1e-6 * fit.get("within", 1)  # R isSingular(): a spread below 1e-4 of the spread within, 1 without one
    none = [name for name, variance in parts if variance <= about_0]
    if not none:
        return None
    without = "without grouped_by= and crossed_with=" if crossed else "without grouped_by="
    if len(none) == len(parts):
        return (f"Note: the variance between groups is about 0 (R calls this a singular fit): {_list_words(none)} "
                f"cannot be told apart by these data, so the model is the same as {without}.")
    rest = next(name for name, variance in parts if variance > about_0)
    return (f"Note: the variance between {none[0]} is about 0 (R calls this a singular fit): they cannot be told apart by "
            f"these data. The variance between {rest} is not 0, so the model is not the same as {without}.")


def _quoted(name) -> str:
    return f'"{name}"'


def _r_name(name: str) -> str:
    plain = name.replace("_", "").replace(".", "").isalnum() and not name[0].isdigit()
    return name if plain else f"`{name}`"


def _r_value(value) -> str:
    """One group value as R writes it in c(...): text in double quotes, TRUE/FALSE, numbers as they are."""
    if isinstance(value, (bool, np.bool_)):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float, np.integer, np.floating)):
        return repr(value.item() if hasattr(value, "item") else value)
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _r_pieces(pieces, levels) -> list[str]:
    """The R formula pieces, with every group column whose baseline order is not R's sorted order written as
    factor(g, levels = c(...)), so the R line gives the same baseline and the same effects (turn_into_categories)."""
    named = {}
    for name, found in (levels or {}).items():
        if list(found) != sorted(found, key=_sort_key):
            named[_r_name(name)] = (f"factor({_r_name(name)}, levels = c("
                                    + ", ".join(_r_value(v) for v in found) + "))")
    if not named:
        return list(pieces)
    out = []
    for piece in pieces:
        sign = " * " if " * " in piece else ":"
        out.append(sign.join(named.get(part, part) for part in piece.split(sign)))
    return out


def _quiet(func, *args):
    """Run func without printing (the filled-in tables of multiple imputation)."""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args)


# ---------------------------------------------------------------------------- reading using=
def _read_using(step: str, using, columns) -> tuple[list[tuple], list[str]]:
    """using= as a list of terms (tuples of column names, in R order) and the R formula pieces."""
    if isinstance(using, str):
        items = [using]
    elif isinstance(using, (list, tuple)) and using:
        items = list(using)
    else:
        raise SimplydataError(f"{step}() needs using= with the columns that explain it.\nFor example, {EXAMPLE}")
    terms, pieces = [], []
    for item in items:
        if not isinstance(item, str) or not item.strip():
            raise SimplydataError(f"Each column in using= is a name in quotes, not {item!r}.\nFor example, {EXAMPLE}")
        text = item.strip()
        if text in columns:
            parts, kind = [text], "main"
        elif "*" in text:
            parts, kind = [p.strip().strip("`") for p in text.split("*")], "cross"
        elif ":" in text:
            parts, kind = [p.strip().strip("`") for p in text.split(":")], "only"
        else:
            parts, kind = [text.strip("`")], "main"
        for part in parts:
            if part not in columns:
                raise column_error(part, columns)
        if len(set(parts)) < len(parts):
            raise SimplydataError(f'"{item}" names the same column twice.')
        sign = " * " if kind == "cross" else ":"
        pieces.append(sign.join(_r_name(p) for p in parts))
        if kind == "cross":
            for size in range(1, len(parts) + 1):
                terms.extend(itertools.combinations(parts, size))
        else:
            terms.append(tuple(parts))
    unique, seen = [], set()
    for term in terms:
        if frozenset(term) not in seen:
            seen.add(frozenset(term))
            unique.append(term)
    unique.sort(key=len)  # R puts main effects first, then two-way, then three-way terms
    return unique, pieces


def _design(data: dict, kinds: dict, levels: dict, terms: list[tuple], bases: dict | None = None):
    """The model matrix exactly as R model.matrix() with treatment contrasts.

    Gives back X, the column labels, which term owns each column (-1 for the intercept)
    and, per column, its parts (label, (group column, group) or None) for the sentences.
    bases= {column: spline basis} puts a column's natural-spline columns in its place (with_knots=)."""
    n = len(next(iter(data.values()))) if data else 0
    term_set = {frozenset(t) for t in terms}
    columns, labels, owner, parts_of = [np.ones(n)], [INTERCEPT], [-1], [[]]
    for index, term in enumerate(terms):
        pieces = []
        for name in term:
            if bases and name in bases:  # with_knots=: the curve's columns, one term together
                pieces.append([(f"{name} (curve part {i + 1})", bases[name][:, i], (CURVE, name))
                               for i in range(bases[name].shape[1])])
                continue
            if kinds[name] == "number":
                pieces.append([(name, data[name], None)])
                continue
            rest = frozenset(term) - {name}
            used = levels[name] if (rest and rest not in term_set) else levels[name][1:]
            values = data[name]
            pieces.append([(f"{name} ({_label(level)})", np.array([v == level for v in values], dtype=float),
                            (name, level)) for level in used])
        for combo in itertools.product(*reversed(pieces)):  # the first column varies fastest, as R
            combo = combo[::-1]
            vector = np.ones(n)
            for _, values, _ in combo:
                vector = vector * values
            columns.append(vector)
            labels.append(" : ".join(c[0] for c in combo))
            owner.append(index)
            parts_of.append([(c[0], c[2]) for c in combo])
    return np.column_stack(columns), labels, np.array(owner), parts_of


# ---------------------------------------------------------------------------- the fit measures
# The numbers of the fit lines of the printout (R squared, AIC, BIC, the model as a whole, the deviance, the variances
# of a mixed model, the rows used: statsmodels res.rsquared, res.aic, res.bic, res.fvalue, res.nobs, res.deviance,
# res.scale) travel with the result, and show="how well it fits" gives them back as a table of their own, one row
# each (R broom::glance(); approved by Manish 2026-12-01). They are not rows of explain()'s table, which has one row
# per term (statsmodels res.params, R broom::tidy()): D2a of 2026-11-30 put them there and mixed them into the effects.
def _measure(model, name, value, **test):
    """One fit measure (a row of the show="how well it fits" table), or a test of the model as a whole (test= its
    statistic name, value, degrees of freedom and p-value)."""
    if value is None:
        return
    value = float(value)
    if not np.isfinite(value) and not test:
        return
    rows = model.setdefault("fit_rows", [])
    rows[:] = [r for r in rows if r["term"] != name]  # a refit says it again: one row each
    rows.append({"term": name, "value": value, **test})


# ---------------------------------------------------------------------------- the fits
# statsmodels batch 5 (approved by Manish 2026-12-03, 5.2): the values of explain(giving_outliers_less_weight=)
LESS_WEIGHT_VALUES = {"M": "Huber's M-estimation (statsmodels RLM, as R MASS::rlm())",
                      "S": "the S-estimator (statsmodels RLMDetS)", "MM": "the MM-estimator (statsmodels RLMDetSMM)"}


def read_less_weight(value):
    """giving_outliers_less_weight= on explain(): False, True (the same as "M"), or the field values "M", "S" and "MM"
    (any capitals). Gives back False or "M", "S" or "MM"."""
    if value is False or value is None:
        return False
    if value is True:
        return "M"
    if isinstance(value, str) and value.strip().upper() in LESS_WEIGHT_VALUES:
        return value.strip().upper()
    if isinstance(value, str) and value.strip().upper() == "MCD":
        raise SimplydataError('giving_outliers_less_weight="MCD" is the minimum covariance determinant, a robust '
                              'covariance table: table.find_correlation_between("x1", "x2", "x3", show="covariance", '
                              'giving_outliers_less_weight="MCD"). For a robust model, "S" or "MM" also resist outliers '
                              'in the using= columns: table.explain("marks", using=["hours"], '
                              'giving_outliers_less_weight="MM").')
    listed = "; ".join(f'"{k}" {v}' for k, v in LESS_WEIGHT_VALUES.items())
    raise SimplydataError(f'giving_outliers_less_weight= is True (the same as "M"), False, or one of the robust '
                          f"estimators: {listed}; not {value!r}.")


def _least_squares(X, y, weights=None):
    """Least squares (R lm()) with statsmodels OLS, or WLS with precision weights (R lm(weights =)): beta,
    unscaled covariance, fitted values, RSS (weighted), log-likelihood (as R logLik()).

    The estimates come from statsmodels' QR fit. The unscaled covariance is taken as R summary.lm() takes it,
    chol2inv() of the QR factor R, that is inv(R) inv(R)' (_qr_unscaled_covariance), and not statsmodels'
    inv(R'R), which squares the condition number: on NIST Longley the standard errors went from 7.97 to 9.42
    digits to 12.6 to 14.2 digits (R lm: about 13)."""
    from statsmodels.regression.linear_model import OLS, WLS

    model = OLS(y, X) if weights is None else WLS(y, X, weights=weights)
    result = model.fit(method="qr")
    return (np.asarray(result.params), _qr_unscaled_covariance(model.wexog), np.asarray(result.fittedvalues),
            float(result.ssr), float(result.llf))


def _qr_unscaled_covariance(wexog):
    """[D] inv(X'X) as R summary.lm() computes it, chol2inv(qr.R(qr(X))): NumPy's QR gives the factor R (the
    columns already whitened by the weights, as statsmodels does), and LAPACK dpotri, through SciPy, gives
    inv(R) inv(R)' from it (dpotri is the routine R's chol2inv calls). This is R's own method, done with NumPy and
    LAPACK instead of taking statsmodels' covariance; it is listed in tests/test_no_own_methods.py, approved by
    Manish 2026-11-22. Source: R's summary.lm() and chol2inv() (R Core Team, the stats and base packages)."""
    from scipy.linalg import lapack

    upper = np.linalg.qr(np.asarray(wexog, dtype=float), mode="r")
    inverse, info = lapack.dpotri(upper)
    if info != 0:  # a zero on R's diagonal: the columns repeat others (the rank check catches this first)
        return np.full((upper.shape[1], upper.shape[1]), np.nan)
    return np.triu(inverse) + np.triu(inverse, 1).T  # dpotri fills the upper triangle only


def _glm(X, y, kind, scale=None, exposure=None, trials=None, alpha=None, link=None, var_weights=None):
    """A GLM with statsmodels GLM, fitted by IRLS as R glm.fit(): binomial (logit), Poisson (log),
    negative binomial with a known alpha = 1 / theta (log), or Gamma (log). exposure= is the
    person-time (R offset = log(time)); trials= the number of tries for successes out of trials
    (R cbind(successes, failures)); var_weights= the precision weights (R glm(weights =)), or the tries when y
    holds shares (quasi-binomial)."""
    import statsmodels.api as sm

    links = sm.families.links
    chosen = {"probit": links.Probit, "cloglog": links.CLogLog, "identity": links.Identity, "sqrt": links.Sqrt,
              "inverse": links.InversePower, "log": links.Log, "logit": links.Logit, "cauchit": links.Cauchy,
              "log-log": links.LogLog, "log of one minus": links.LogC}.get(link)
    if kind == "binomial":
        family = sm.families.Binomial(link=chosen()) if chosen else sm.families.Binomial()
    elif kind == "gamma" and chosen:
        family = sm.families.Gamma(link=chosen())
    elif kind == "poisson" and chosen:
        family = sm.families.Poisson(link=chosen())
    elif kind == "negbin" and link == "negative binomial":  # the link needs the alpha too (statsmodels)
        family = sm.families.NegativeBinomial(alpha=alpha, link=links.NegativeBinomial(alpha=alpha))
    elif kind == "negbin":
        family = sm.families.NegativeBinomial(alpha=alpha)
    elif kind == "gamma":
        family = sm.families.Gamma(link=sm.families.links.Log())
    else:
        family = sm.families.Poisson()
    endog = y if trials is None else np.column_stack([y, trials - y])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # perfect separation and step warnings: the notes say it in words
        with np.errstate(all="ignore"):
            return sm.GLM(endog, X, family=family, exposure=exposure, var_weights=var_weights).fit(
                method="IRLS", tol=1e-10, maxiter=50, scale=scale)


def _effects(k: int) -> str:
    """"1 effect", "3 effects"."""
    return f"{k} effect" + ("" if k == 1 else "s")


def _negative_binomial(X, y, exposure=None):
    """R MASS::glm.nb(): theta by maximum likelihood (statsmodels NegativeBinomial, NB2), then the
    GLM with that theta held, whose standard errors are the ones glm.nb reports."""
    from statsmodels.discrete.discrete_model import NegativeBinomial

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with np.errstate(all="ignore"):
            full = NegativeBinomial(y, X, exposure=exposure, loglike_method="nb2").fit(
                method="bfgs", maxiter=1000, gtol=1e-10, disp=0)
            full = NegativeBinomial(y, X, exposure=exposure, loglike_method="nb2").fit(
                start_params=full.params, method="newton", maxiter=100, disp=0)
    alpha = float(full.params[-1])
    return alpha, full


def _glmer(X, y, groups, family, slopes=(), exposure=None, trials=None, link=None, inner=None, crossed=None):
    """A generalised linear mixed model with a random intercept per group: R lme4::glmer() itself
    (Laplace approximation, R's defaults), on the same model matrix as explain() builds. exposure=
    adds offset(log(time)), trials= fits cbind(yes, tries - yes), link= another link than R's default."""
    from .._r import r_call
    from .models_r import LME4_TROUBLE

    random = "(1 + Z | g)" if slopes else "(1 | g)"
    extra = {"Z": np.asarray(X, dtype=float)[:, list(slopes)]} if slopes else {}
    left, offset = "y", ""
    if trials is not None:
        left, extra["n"] = "cbind(y, n - y)", np.asarray(trials, dtype=float)
    if exposure is not None:
        offset, extra["t"] = " + offset(log(t))", np.asarray(exposure, dtype=float)
    chosen = f"{family}(link = '{link}')" if link else family
    nakagawa = ("tryCatch(suppressWarnings(suppressMessages(unname(unlist(performance::r2_nakagawa(m))))), "
                "error = function(e) c(NA_real_, NA_real_))")
    if slopes:  # performance needs the slope columns by name (see nakagawa_code)
        from .models_r import nakagawa_code

        nakagawa = nakagawa_code(X.shape[1], slopes, "lme4::glmer", f", family = {chosen}", left,
                                 " + offset(log(t))" if exposure is not None else "",
                                 [name for name in ("n", "t") if name in extra])
    inner_code = "inner = NULL, "
    if inner is not None:  # groups inside groups: (1 | g/h), h numbered within g by R itself
        random, extra["h"] = "(1 | g/h)", np.asarray(inner, dtype=object)
        inner_code = ("inner = as.numeric(lme4::VarCorr(m)[['h:g']][1]), "
                      "inner_ranef = unname(lme4::ranef(m)[['h:g']][, 1]), "
                      "inner_ranef_groups = rownames(lme4::ranef(m)[['h:g']]), ")
    crossed_code = "crossed = NULL, "
    if crossed is not None:  # crossed_with=: (1 | g) + (1 | c); VarCorr() rows put in the order g, c
        random += " + (1 | c)"
        extra["c"] = np.asarray(crossed, dtype=object)
        crossed_code = "crossed = as.numeric(lme4::VarCorr(m)$c[1]), "
    out = r_call(
        f"m <- lme4::glmer({left} ~ 0 + X{offset} + {random}, family = {chosen}); "
        "vc <- as.data.frame(lme4::VarCorr(m)); vc <- rbind(vc[vc$grp == 'g', ], vc[vc$grp != 'g', ]); "
        "list(beta = unname(lme4::fixef(m)), cov = unname(as.matrix(stats::vcov(m))), "
        f"between = as.numeric(lme4::VarCorr(m)$g[1]), {inner_code}{crossed_code}is_cor = !is.na(vc$var2), "
        "vcov = vc$vcov, "
        "sdcor = vc$sdcor, loglik = as.numeric(stats::logLik(m)), "
        "aic = stats::AIC(m), bic = stats::BIC(m), fitted = unname(stats::fitted(m)), singular = lme4::isSingular(m), "
        f"nakagawa = {nakagawa}, "
        "pearson = unname(stats::residuals(m, type = 'pearson')), ranef = unname(lme4::ranef(m)$g[, 1]), "
        "ranef_groups = rownames(lme4::ranef(m)$g), "
        "trouble = " + LME4_TROUBLE.format(msgs="m@optinfo$conv$lme4$messages") + ")",
        packages=("lme4", "performance"), what="A mixed model for yes/no or counts (R lme4::glmer())",
        python_note="statsmodels has only Bayesian approximations for these (BinomialBayesMixedGLM), which give "
                    "other numbers",
        y=np.asarray(y, dtype=float), X=np.asarray(X, dtype=float), g=np.asarray(groups, dtype=object), **extra)
    k = X.shape[1]
    return {"beta": np.asarray(out["beta"], dtype=float),
            "cov": np.asarray(out["cov"], dtype=float).reshape(k, k),
            "fitted": np.asarray(out["fitted"], dtype=float), "between": float(out["between"][0]),
            "loglik": float(out["loglik"][0]), "aic": float(out["aic"][0]), "bic": float(out["bic"][0]),
            "nakagawa": np.atleast_1d(out["nakagawa"]).astype(float), "family": family,
            "singular": bool(out["singular"][0]), "trouble": bool(out["trouble"][0]),
            "converged": not bool(out["trouble"][0]), "parts": _variance_parts(out, len(slopes)),
            "inner": float(np.atleast_1d(out["inner"])[0]) if out.get("inner") is not None else None,
            "crossed": float(np.atleast_1d(out["crossed"])[0]) if out.get("crossed") is not None else None,
            "pearson": np.asarray(out["pearson"], dtype=float), "ranef": np.atleast_1d(out["ranef"]).astype(float),
            "ranef_groups": [str(g) for g in np.atleast_1d(out["ranef_groups"])],
            "inner_ranef": np.atleast_1d(out["inner_ranef"]).astype(float) if inner is not None else None,
            "inner_ranef_groups": ([str(g) for g in np.atleast_1d(out["inner_ranef_groups"])] if inner is not None
                                   else None)}


def _nested_mixed(X, y, outer, inner, reml=True):
    """Groups inside groups, R lme4::lmer(y ~ ... + (1 | outer/inner), REML = TRUE): statsmodels MixedLM with a
    random intercept per outer group and a variance component for the inner groups within each (the same REML
    optimum as lme4); fixed effects and their errors from the fixed-effects block, as lme4 vcov()."""
    import pandas as pd
    from statsmodels.regression.mixed_linear_model import MixedLM
    from statsmodels.tools.sm_exceptions import ConvergenceWarning

    exog_vc, inner_names = {"inner": {}}, {}
    for g in dict.fromkeys(outer.tolist()):
        here = outer == g
        dummies = pd.get_dummies(pd.Series(inner[here], dtype=object))
        exog_vc["inner"][g] = dummies.to_numpy(dtype=float)
        inner_names[g] = [f"{h}:{g}" for h in dummies.columns]  # as R names them, inner:outer
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        model = MixedLM(y, X, groups=outer, exog_re=np.ones((len(y), 1)), exog_vc=exog_vc)
        try:
            result = model.fit(reml=reml, method=["powell", "lbfgs"])
        except (np.linalg.LinAlgError, ValueError):
            if all(len(names) == 1 for names in inner_names.values()):
                raise SimplydataError("Each group of the first column in grouped_by= holds only one group of the second, so "
                                      "the data cannot split the variance between the two, and the model cannot be fitted. "
                                      "Give the first column alone in grouped_by=.") from None
            raise SimplydataError(f"The model with groups inside groups cannot be fitted to these {len(y)} rows: there are "
                                  "too few rows for so many groups, or the rows of a group hardly differ. Give one "
                                  "column in grouped_by= instead of two.") from None
    trouble = any(issubclass(w.category, ConvergenceWarning) for w in caught) or not result.converged
    # Powell stops a little short of the optimum (the school data: log-likelihood -616.183907 against lme4's
    # -616.183892); a BFGS step from there reaches lme4's (chapter 12 of the statistics book). Its own warnings do
    # not count: it is kept only when it converged to a likelihood at least as high
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            finer = model.fit(reml=reml, start_params=result.params_object, method="bfgs", gtol=1e-8)
            if finer.converged and finer.llf >= result.llf:
                result = finer
        except (np.linalg.LinAlgError, ValueError):
            pass
    k = X.shape[1]
    hessian = result.model.hessian(result.params_object)
    hessian = hessian[0] if isinstance(hessian, tuple) else hessian
    return {"beta": np.asarray(result.fe_params), "cov": np.linalg.inv(-np.asarray(hessian)[:k, :k]),
            "fitted": np.asarray(result.fittedvalues), "between": max(float(np.asarray(result.cov_re)[0, 0]), 0.0),
            "inner": max(float(np.atleast_1d(result.vcomp)[0]), 0.0), "within": float(result.scale),
            "trouble": trouble, "loglik": float(result.llf),
            # each group's own level and each inner group's own level (the BLUPs, as lme4 ranef())
            "ranef_groups": sorted((str(g) for g in result.random_effects), key=str),
            "ranef": np.array([float(np.asarray(result.random_effects[g])[0])
                               for g in sorted(result.random_effects, key=str)]),
            "inner_ranef_groups": [name for g in result.random_effects for name in inner_names[g]],
            "inner_ranef": np.array([float(v) for g in result.random_effects
                                     for v in np.asarray(result.random_effects[g])[1:]])}


def _variance_parts(out, slopes):
    """lme4 VarCorr() as R's as.data.frame() gives it, read by position: the variance of each group's
    starting level, of each own slope, and the correlations between them."""
    is_cor = np.atleast_1d(out["is_cor"]).astype(bool)
    vcov, sdcor = np.atleast_1d(out["vcov"]).astype(float), np.atleast_1d(out["sdcor"]).astype(float)
    k = slopes + 1
    variances = vcov[:k]
    correlations = [float(sdcor[i]) for i in range(k, len(vcov)) if is_cor[i]]
    return {"variances": [float(v) for v in variances], "correlations": correlations}


def _gee(X, y, groups, outcome, corr, exposure=None, link=None, rows_back=None, inner=None):
    """Effects for the whole population: statsmodels GEE with a robust (sandwich) covariance, the
    scale without a degrees-of-freedom correction (ddof_scale=0), as R geepack::geeglm(). exposure= is
    the time (R offset(log(time))); link= "probit" or "cloglog" for yes or no.

    statsmodels batch 7 (approved by Manish 2026-12-03): corr="unstructured" is statsmodels Unstructured with time=
    the position of each row in its group (0, 1, 2 ... in table order), "stationary" Stationary(max_lag=rows_back,
    grid=True) (the gap between rows counted in table order) and "nested" Nested() with dep_data= the inner groups."""
    import statsmodels.api as sm

    links = {"probit": sm.families.links.Probit, "cloglog": sm.families.links.CLogLog}
    family = {"numbers": sm.families.Gaussian(),
              "yes or no": sm.families.Binomial(links[link]()) if link else sm.families.Binomial(),
              "counts": sm.families.Poisson()}[outcome]
    extra = {}
    if corr == "unstructured":
        structure = sm.cov_struct.Unstructured()
        extra["time"] = _positions(groups)
    elif corr == "stationary":
        structure = sm.cov_struct.Stationary(max_lag=rows_back, grid=True)
    elif corr == "nested":
        structure = sm.cov_struct.Nested()
        extra["dep_data"] = np.asarray([_label(v) for v in inner], dtype=object)
    else:
        structure = sm.cov_struct.Exchangeable() if corr == "exchangeable" else sm.cov_struct.Independence()
    failed = None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            result = sm.GEE(y, X, groups=groups, family=family, cov_struct=structure, exposure=exposure,
                            **extra).fit(maxiter=200, ctol=1e-10, ddof_scale=0)
        except (np.linalg.LinAlgError, ValueError) as error:
            if corr not in STATSMODELS_ONLY_STRUCTURES:
                raise
            failed = f"{type(error).__name__}: {error}"
    if corr in STATSMODELS_ONLY_STRUCTURES and (failed or not np.all(np.isfinite(np.asarray(result.params)))
                                                or not np.all(np.isfinite(np.asarray(result.cov_robust)))):
        # statsmodels batch 7 (chain sweep): statsmodels stops, or gives NaN without a word, when its working
        # correlation cannot be estimated from the rows (for example rows sorted so that a group's order is lost)
        name = {"unstructured": 'within_groups="each pair its own"', "stationary": 'within_groups="by gap in time"',
                "nested": "groups inside groups"}[corr]
        raise SimplydataError(
            f"statsmodels GEE could not estimate the working correlation of {name} from these rows"
            f"{' (' + failed + ')' if failed else ' (it gave no finite estimates)'}. It takes the rows of each group "
            "in table order, so sort the table into time order within each group first, or use "
            'within_groups="alike" (one correlation for every pair of rows), which does not depend on the order.')
    alpha = float(np.atleast_1d(structure.dep_params)[0]) if corr == "exchangeable" else 0.0
    out = {"beta": np.asarray(result.params), "cov": np.asarray(result.cov_robust),
           "fitted": np.asarray(result.fittedvalues), "alpha": alpha, "scale": float(result.scale),
           "pearson": np.asarray(result.resid_pearson),  # check_model_of(effects=), as R geepack plot.geeglm()
           "trouble": any("converge" in str(w.message).lower() for w in caught),
           # statsmodels: "At least one covariance matrix was not PSD and required projection" (as ordinal GEE)
           "projected": any("not psd" in str(w.message).lower() for w in caught)}
    if corr == "unstructured":
        out["pairs"] = np.asarray(structure.dep_params, dtype=float)  # the q x q working correlations
    elif corr == "stationary":
        out["gaps"] = np.asarray(structure.dep_params, dtype=float)[1:]  # gap 1 .. rows_back (gap 0 is 1)
    elif corr == "nested":
        # as statsmodels Nested.summary(): groups, inner, and the residual from the structure's own scale
        parts = np.asarray(structure.vcomp_coeff, dtype=float)
        out.update(between=float(parts[0]), inner=float(parts[1]), within=float(structure.scale - parts.sum()))
    return out


def _positions(groups):
    """The position of each row in its group (0, 1, 2 ...), the rows in table order: statsmodels Unstructured's
    time=."""
    seen = {}
    positions = np.empty(len(groups), dtype=np.int64)
    for i, g in enumerate(groups.tolist()):
        positions[i] = seen.get(g, 0)
        seen[g] = positions[i] + 1
    return positions


def _interaction_note(model) -> str:
    """With an interaction ("class * breakfast"), the effect printed for a column that is also inside the interaction
    is its effect where the other columns of the interaction are at their baseline (a group column) or at 0 (a number
    column; at its average for standardised effects), as R's coefficients are: not its effect over all of them. The
    line above the effects says they hold the other columns fixed, so this note says where (the statistics book,
    chapter 8, found the printout silent on it)."""
    terms = [tuple(t) for t in model.get("terms") or ()]
    kinds, levels = model.get("kinds") or {}, model.get("levels") or {}
    where_zero = "at its average" if model.get("standardised") else "0"
    order = {v: i for i, v in enumerate(model.get("variables") or ())}
    # the columns first (in the order of the model), then the smaller interactions inside a bigger one ("hours :
    # breakfast" inside "hours * breakfast * class" holds only where "class" is at its baseline)
    inside = sorted((t for t in terms if any(set(t) < set(b) for b in terms)),
                    key=lambda t: (len(t), [order.get(v, 0) for v in t]))
    parts, groups_inside = [], False
    for t in inside:
        others = list(dict.fromkeys(u for b in terms if set(t) < set(b) for u in b if u not in t))
        at = []
        for u in others:
            if kinds.get(u) == "group" and levels.get(u):
                at.append(f'"{u}" is "{_label(levels[u][0])}"')
                groups_inside = True
            elif kinds.get(u) == "number":
                at.append(f'"{u}" is {where_zero}')
        if at:
            parts.append(f'"{" : ".join(t)}" where {_list_words(at)}')
    if not parts:
        return ""
    closing = (" find_model_averages_of() gives the averages of a group column over the other groups."
               if groups_inside or any(kinds.get(v) == "group" for t in inside for v in t) else "")
    return ("Note: the model has an interaction, so the effect printed for a column inside it holds only where the "
            f"other columns of the interaction are at the values named here, not over all the rows: "
            f"{'; '.join(parts)}.{closing}")


# ---------------------------------------------------------------------------- the words
def _call_example(column, using, **options):
    """table.explain(...) written with the user's own column, using= and the options given (None left out), for the
    "leave out ..." refusals of explain's statsmodels routes: the call without the options that do not go."""
    parts = [repr(list(column)) if isinstance(column, (list, tuple)) else f'"{column}"']
    if using is not None:
        parts.append(f"using={list(using)!r}" if isinstance(using, (list, tuple)) else f"using={using!r}")
    parts += [f"{name}={value!r}" for name, value in options.items() if value is not None]
    return "table.explain(" + ", ".join(parts).replace("'", '"') + ")"


class ModelWords:
    # ------------------------------------------------------------------ gathering the data
    def _model_parts(self, step, column, using, outcome, grouped_by, empty_cells, time=None, out_of=None, extra=()):
        """Check every input and gather the columns (empty cells kept, as masks). extra= [(option, column)] are
        more columns to read: weights=, matched_by=, crossed_with= (one column each, not explained or in using=)
        and the columns of zero_part_using= (which may also be in using=)."""
        self._need_name(step, "the column to explain", column, EXAMPLE)
        self._need_columns(column)
        if isinstance(outcome, str) and outcome not in OUTCOMES and "log" in outcome.lower() \
                and "number" in outcome.lower():
            # coordinator's decision 2026-12-03: a log link on numbers has no route of its own; the nearest model
            # explain() fits is the Gamma GLM with a log link, and the exact one is statsmodels' (a hand-over)
            using_shown = (f"using={list(using)!r}" if isinstance(using, (list, tuple)) else
                           f"using={using!r}").replace("'", '"')
            raise SimplydataError(
                f'.{step}() does not know outcome="{outcome}": it has no normal (Gaussian) model with a log link. '
                f'For positive numbers, outcome="positive numbers" fits a log link (a Gamma GLM: each effect '
                f'multiplies the average, as R glm(family = Gamma(link = "log"))):\n'
                f'  table.explain("{column}", {using_shown}, outcome="positive numbers")\n'
                "The normal model with a log link itself is statsmodels': table.as_pandas() hands the table to "
                f'pandas (df), then smf.glm("{column} ~ ...", data=df, family=sm.families.Gaussian('
                "sm.families.links.Log())).fit(), as R glm(family = gaussian(link = \"log\")).")
        self._check_choice(step, "outcome", outcome, OUTCOMES)
        self._check_choice(step, "empty_cells", empty_cells, EMPTY_CELLS)
        terms, pieces = _read_using(step, using, self._columns)
        variables = list(dict.fromkeys(name for term in terms for name in term))
        if column in variables:
            raise SimplydataError(f'"{column}" cannot both be explained and be in using=.\nFor example, {EXAMPLE}')
        if grouped_by is not None:
            self._need_name(step, "grouped_by=", grouped_by, EXAMPLE)
            self._need_columns(grouped_by)
            if grouped_by == column or grouped_by in variables:
                raise SimplydataError(f'"{grouped_by}" cannot be the grouped_by= column and also be explained or '
                                      "be in using=.")
            # statsmodels batch 7, 7.4: explain() fits ordered groups with GEE (checked in _check_ordinal_gee)
            ordinal = step == "explain" and outcome in ("ordered groups", "groups")
            if outcome not in ("numbers", "yes or no", "counts") and not ordinal:
                raise SimplydataError(
                    f'grouped_by= works with outcome="numbers", "yes or no" or "counts", not "{outcome}". For counts '
                    'that vary more than Poisson allows, use outcome="counts": the groups take up some of that '
                    "extra spread."
                )
            if empty_cells != "leave out":
                raise SimplydataError(
                    'empty_cells="multiple imputation" cannot be used with grouped_by= yet: filling in empty cells '
                    'would need to respect the groups. Use the default empty_cells="leave out".'
                )
        for option, value in (("time=", time), ("out_of=", out_of)):
            if value is None:
                continue
            self._need_name(step, option, value, EXAMPLE)
            self._need_columns(value)
            if value == column or value in variables or value == grouped_by:
                raise SimplydataError(f'"{value}" cannot be {option} and also be explained, in using= or grouped_by=.')
        if time is not None and outcome not in COUNT_OUTCOMES:
            raise SimplydataError(f'time= (the time each row was followed) is for counts: outcome="counts", '
                                  f'"counts (overdispersed)" or "counts that vary a lot", not "{outcome}".')
        for option, value in extra:
            self._need_columns(value)
            if option == "zero_part_using=":
                if value == column:
                    raise SimplydataError(f'"{value}" cannot both be explained and be in zero_part_using=.')
                continue
            if value == column or value in variables or value in (grouped_by, time, out_of):
                raise SimplydataError(f'"{value}" cannot be {option} and also be explained, in using=, grouped_by=, '
                                      "time= or out_of=.")
        if out_of is not None and not outcome.startswith("yes or no"):
            raise SimplydataError('out_of= (the number of tries in each row) goes with outcome="yes or no": the '
                                  'column to explain then holds the number of yes out of that many tries.')
        if (time is not None or out_of is not None) and empty_cells != "leave out":
            if empty_cells != "leave out":
                raise SimplydataError("time= and out_of= cannot be used with multiple imputation yet.")
        frame = self._frame
        names = [column] + variables + ([grouped_by] if grouped_by is not None else [])
        names += [v for v in (time, out_of) if v is not None]
        names += [v for _, v in extra if v not in names]
        # whole numbers that only say which rows belong together are read as they are: as decimals, ids above 2**53
        # that lie close together would become one id
        ids = {grouped_by, *(v for option, v in extra if option in ("matched_by=", "crossed_with=", "robust_errors="))}
        ids -= {column, time, out_of, *variables}
        raw, missing, kinds = {}, {}, {}
        for name in names:
            dtype = frame.schema[name]
            if dtype.is_temporal():
                raise SimplydataError(f'"{name}" holds dates or times, which {step}() cannot use. Make a number '
                                      "from them first, for example with table.add_column_with_part_of_date().")
            if dtype.is_numeric() and not (name in ids and dtype.is_integer()):
                values = frame[name].cast(nw.Float64).to_numpy().astype(float)
                raw[name], missing[name], kinds[name] = values, np.isnan(values), "number"
            else:
                values = frame[name].to_list()
                gone = np.array([_missing(v) for v in values], dtype=bool)
                raw[name], missing[name], kinds[name] = np.array(values, dtype=object), gone, "group"
        if grouped_by is not None:
            kinds[grouped_by] = "group"
        for option, value in extra:
            if option in ("matched_by=", "crossed_with="):
                kinds[value] = "group"
        used = np.ones(len(frame), dtype=bool)
        if empty_cells != "multiple imputation":  # rows with an empty cell are left out, so they stop nothing here
            used = ~np.any([missing[name] for name in names], axis=0)
        for name in names:
            if raw[name].dtype.kind == "f":  # also a grouped_by= column, where it would be a group of its own
                _no_infinite(name, raw[name][used], "no model can be fitted")
        return terms, pieces, variables, raw, missing, kinds

    @staticmethod
    def _outcome_values(column, outcome, values, kind):
        """The outcome as floats (yes = 1) and the words saying which value counts as yes."""
        if outcome != "yes or no":
            if kind != "number":
                hint = ' For a yes/no column use outcome="yes or no".' if len(set(values.tolist())) == 2 else ""
                raise SimplydataError(f'outcome="{outcome}" needs "{column}" to hold numbers; it holds text.{hint}')
            y = values.astype(float)
            if outcome == "positive numbers":
                if np.any(y <= 0):
                    raise SimplydataError(f'outcome="positive numbers" needs numbers above 0 in "{column}"; '
                                          f"{int((y <= 0).sum())} are 0 or below.")
            elif outcome != "numbers" and (np.any(y < 0) or np.any(y != np.round(y))):
                raise SimplydataError(f'outcome="{outcome}" needs whole numbers of 0 or more in "{column}" (counts).')
            elif outcome != "numbers" and len(y) and not y.any():
                raise SimplydataError(f'Every count in "{column}" is 0 in the rows used, so there is nothing to explain.')
            same = all_the_same(y) if outcome in ("numbers", "positive numbers") else None
            if same is not None:
                raise SimplydataError(f'Every number in "{column}" is the same ({_num(y[0])}){same} in the rows used, so there '
                                      "is nothing to explain.")
            if outcome == "numbers" and len(y) > 1:
                _spreads([column], [y])  # stops when the numbers are too big or too close to 0 for their squares
            if outcome == "numbers" and set(np.unique(y).tolist()) == {0.0, 1.0}:
                print(f'Note: "{column}" holds only 0 and 1; for a yes/no outcome use outcome="yes or no".')
            return y, None
        distinct = sorted(set(values.tolist()), key=_sort_key)
        _labels_apart(column, distinct)
        if len(distinct) != 2:
            found = ("only " + _list_words(f'"{_label(v)}"' for v in distinct)) if len(distinct) < 2 else (
                f"{len(distinct)} different values")
            raise SimplydataError(f'outcome="yes or no" needs "{column}" to hold exactly 2 different values; it has '
                                  f"{found}.")
        lowered = {str(v).strip().lower(): v for v in distinct}
        yes = None
        for word, other in YES_NO_PAIRS:
            if set(lowered) == {word, other}:
                yes = lowered[word]
                why = f'counted as yes: "{column}" = "{_label(yes)}"'
        if yes is None:
            yes = distinct[1]
            why = (f'counted as yes: "{column}" = "{_label(yes)}" (the second value in sorted order, as R; '
                   f'"{_label(distinct[0])}" is no)')
        return np.array([v == yes for v in values], dtype=float), why

    @staticmethod
    def _successes(column, out_of, raw, kinds, keep):
        """Successes out of trials: the yes counts, the words, and the trials (R cbind(yes, no))."""
        if kinds[column] != "number" or kinds[out_of] != "number":
            raise SimplydataError(f'With out_of=, "{column}" holds the number of yes and "{out_of}" the number of '
                                  "tries, both as numbers.")
        y, trials = raw[column][keep].astype(float), raw[out_of][keep].astype(float)
        if np.any(y < 0) or np.any(y != np.round(y)) or np.any(trials != np.round(trials)):
            raise SimplydataError(f'"{column}" and "{out_of}" need whole numbers of 0 or more.')
        if np.any(y > trials):
            raise SimplydataError(f'"{column}" is more than "{out_of}" in {int((y > trials).sum())} rows; the number '
                                  "of yes cannot be more than the number of tries.")
        if np.any(trials <= 0):
            raise SimplydataError(f'"{out_of}" needs at least 1 try in every row.')
        return y, f'counted as yes: the number in "{column}" out of "{out_of}" tries', trials

    # ------------------------------------------------------------------ fitting one model
    @staticmethod
    def _fit_one(kind, X, y, groups=None, family="binomial", exposure=None, trials=None, link=None, grouping=None,
                 weights=None, method=None):
        grouping = grouping or {}
        if kind in ("rlm", "rlm-s", "rlm-mm"):
            from .models_extra import fit_robust

            return fit_robust(X, y, kind)
        if kind in ("riskratio", "logbinomial"):
            from .models_extra import fit_risk_ratios

            return fit_risk_ratios(X, y, "modified poisson" if kind == "riskratio" else "log-binomial")
        if kind == "gee":
            from .models_r import geeglm_r

            # R itself for AR-1 (statsmodels' estimator differs from geepack's) and for successes out of tries
            # (statsmodels GEE with weights gives other numbers than geepack's cbind(yes, no))
            if grouping["corr"] == "ar1" or trials is not None:
                out = geeglm_r(grouping["model"], grouping["corr"], exposure=exposure, trials=trials, link=link)
                k = X.shape[1]
                return {"beta": np.asarray(out["beta"], dtype=float),
                        "cov": np.asarray(out["cov"], dtype=float).reshape(k, k),
                        "fitted": np.asarray(out["fitted"], dtype=float),
                        "alpha": float(np.atleast_1d(out["alpha"])[0]),
                        "scale": float(np.atleast_1d(out["scale"])[0]) if grouping["outcome"] == "numbers" else 1.0,
                        "trouble": False}
            return _gee(X, y, groups, grouping["outcome"], grouping["corr"], exposure=exposure, link=link,
                        rows_back=grouping.get("rows_back"), inner=grouping.get("inner_groups"))
        if kind == "mixed" and grouping.get("inner"):
            return _nested_mixed(X, y, groups, grouping["inner_groups"])
        if kind == "mixed" and (grouping.get("slope_cols") or grouping.get("ddf")
                                or grouping.get("crossed_groups") is not None):
            from .models_r import lmer_r

            if grouping.get("ddf") == "Kenward-Roger" and len(y) > KENWARD_ROGER_NOTE_ROWS:
                print(f"Note: Kenward-Roger works with a matrix of {len(y)} by {len(y)} rows (R pbkrtest), so with this "
                      "many rows it is slow and needs a lot of memory; emmeans switches it off above 3000 rows "
                      '(pbkrtest.limit). p_value_by="satterthwaite" (R lmerTest) needs no such matrix.')
            out = lmer_r(grouping["model"], grouping.get("slope_cols", ()), grouping.get("ddf"),
                         grouping.get("tested", ()))
            k = X.shape[1]
            parts = _variance_parts(out, len(grouping.get("slope_cols", ())))
            vcov = np.atleast_1d(out["vcov"]).astype(float)
            fit = {"beta": np.asarray(out["beta"], dtype=float),
                   "cov": np.asarray(out["cov"], dtype=float).reshape(k, k),
                   "fitted": np.asarray(out["fitted"], dtype=float), "between": parts["variances"][0],
                   "within": float(vcov[-1]), "trouble": bool(np.atleast_1d(out["trouble"])[0]),
                   "singular": bool(np.atleast_1d(out["singular"])[0]), "parts": parts, "by_r": True,
                   "loglik": float(np.atleast_1d(out["loglik"])[0]), "values": int(np.atleast_1d(out["values"])[0]),
                   "nakagawa": np.atleast_1d(out["nakagawa"]).astype(float) if "nakagawa" in out else None}
            if out.get("crossed") is not None:
                fit["crossed"] = float(np.atleast_1d(out["crossed"])[0])
            if grouping.get("ddf"):  # "satt": the t- and F tests of lmerTest, with the ddf named in fit["ddf"]
                fit["satt"] = {key: np.atleast_1d(out[key]).astype(float) for key in
                               ("df", "low", "high", "p", "f", "numdf", "dendf", "fp")}
                fit["ddf"] = grouping["ddf"]
            return fit
        if kind == "lm":
            beta, unscaled, fitted, rss, llf = _least_squares(X, y, weights)
            df = len(y) - X.shape[1]
            out = {"beta": beta, "cov": unscaled * (rss / df), "fitted": fitted, "rss": rss, "df": df, "loglik": llf}
            if weights is not None:  # R summary.lm() with weights: the weighted R squared (statsmodels WLS)
                from statsmodels.regression.linear_model import WLS

                out.update(weights=weights, r2=float(WLS(y, X, weights=weights).fit(method="qr").rsquared))
            return out
        if kind == "mixed":
            from statsmodels.regression.mixed_linear_model import MixedLM
            from statsmodels.tools.sm_exceptions import ConvergenceWarning

            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                # Powell first, then L-BFGS: reaches the REML optimum as closely as lme4 does
                result = MixedLM(y, X, groups=groups).fit(reml=True, method=["powell", "lbfgs"])
            trouble = any(issubclass(w.category, ConvergenceWarning) for w in caught) or not result.converged
            between, within = max(float(np.asarray(result.cov_re)[0, 0]), 0.0), float(result.scale)
            # lme4 vcov(): the fixed-effects block of the information alone (statsmodels' cov_params()
            # inverts the whole Hessian, variances included, which gives slightly different errors)
            k = X.shape[1]
            hessian = result.model.hessian(result.params_object)
            hessian = hessian[0] if isinstance(hessian, tuple) else hessian
            # each group's own starting level (the BLUPs, as lme4 ranef()), in sorted group order
            levels = sorted(result.random_effects, key=str)
            return {"beta": np.asarray(result.fe_params), "cov": np.linalg.inv(-np.asarray(hessian)[:k, :k]),
                    "fitted": np.asarray(result.fittedvalues), "between": between, "within": within,
                    "trouble": trouble, "ranef_groups": [str(g) for g in levels], "loglik": float(result.llf),
                    "ranef": np.array([float(np.asarray(result.random_effects[g])[0]) for g in levels])}
        if kind == "glmm":
            return _glmer(X, y, groups, family, grouping.get("slope_cols", ()), exposure=exposure, trials=trials,
                          link=link, inner=grouping.get("inner_groups"), crossed=grouping.get("crossed_groups"))
        alpha, full = (None, None)
        if kind == "negbin":
            alpha, full = _negative_binomial(X, y, exposure)
            if not (np.isfinite(alpha) and alpha > 1e-8):
                raise SimplydataError(
                    "These counts do not vary more than a Poisson model allows, so the negative binomial theta grows "
                    'without limit (R MASS::glm.nb() stops with "iteration limit reached"). Use outcome="counts" '
                    "(Poisson regression) instead.")
        family = GLM_FAMILY.get(kind, "poisson")
        endog, var_weights, glm_trials = y, weights, trials
        if kind == "quasibinomial":  # the shares, with the tries as weights: R's Pearson dispersion (see models_extra)
            endog, var_weights, glm_trials = y / trials, trials, None
        try:
            result = _glm(X, endog, family, scale="X2" if kind in ("quasipoisson", "gamma", "quasibinomial") else None,
                          exposure=exposure, trials=glm_trials, alpha=alpha, link=link, var_weights=var_weights)
        except ValueError:  # statsmodels' IRLS left the range of the link (NaN in its working values)
            if link not in BATCH4_LINKS:
                raise
            result = None
        if link in BATCH4_LINKS and (result is None or not result.converged or not np.isfinite(result.llf)):
            raise SimplydataError(f'statsmodels GLM could not fit link="{link}" to these rows: its steps left the range '
                                  "the link allows (some expected values fall outside it, and statsmodels warns that "
                                  "this link does not respect the range of the family). The outcome's default link "
                                  "fits them.")
        df = len(y) - X.shape[1]
        out = {"beta": np.asarray(result.params), "cov": np.asarray(result.cov_params()),
               "fitted": np.asarray(result.fittedvalues), "deviance": float(result.deviance),
               "null_deviance": float(result.null_deviance), "df": df, "converged": bool(result.converged),
               "loglik": float(result.llf), "aic": float(result.aic), "llnull": float(result.llnull),
               "result": result}
        if kind == "quasibinomial":
            out.update(endog=endog, var_weights=var_weights)
        elif weights is not None:
            out.update(var_weights=weights, weights=weights)
        if kind in ("quasipoisson", "gamma", "quasibinomial"):
            out["dispersion"] = float(result.scale)
        if kind == "negbin":  # as R glm.nb: the log-likelihood and AIC count theta as one more value
            # the model with no columns refitted with its own theta, as R glm.nb(y ~ 1) for McFadden's R squared
            null = _negative_binomial(np.ones((len(y), 1)), y, exposure)[1]
            # link="negative binomial": the GLM's own log-likelihood at that alpha (the log-link fit gave the alpha)
            llf = float(result.llf) if link == "negative binomial" else float(full.llf)
            out.update(alpha=alpha, theta=1 / alpha, loglik=llf, llnull=float(null.llf),
                       aic=float(-2 * llf + 2 * (X.shape[1] + 1)))
        out.update(exposure=exposure, trials=trials if kind != "quasibinomial" else None, link=link)
        return out

    def _group_levels(self, name, values):
        """The groups of a group column in a model, the first being the baseline: the order turn_into_categories
        gave (as R uses the factor's levels and statsmodels a pandas Categorical's), otherwise sorted (as R)."""
        found = sorted(set(values.tolist()), key=_sort_key)
        _labels_apart(name, found)
        order = category_order(self, name)
        if not order:
            return found
        ordered = [v for v in order if v in found]
        return ordered + [v for v in found if v not in ordered]

    def _fit_model(self, step, column, outcome, grouped_by, terms, variables, raw, kinds, keep, time=None,
                   out_of=None, link=None, grouping=None, weights=None, splines=None, kind=None, fit=True):
        """Fit the model on the rows in keep; a dict with everything the printing needs (fit=False: checked and set
        up only, for the Bayesian route, where R rstanarm fits it). weights= the precision
        weights of the rows kept, splines= {column: inner knots} for with_knots=, kind= another kind of model than
        the outcome's own (robust regression, risk ratios)."""
        n = int(keep.sum())
        if n == 0:
            raise SimplydataError(f"{step}() found no rows with a value in every column it needs.")
        exposure = trials = None
        if out_of is not None:
            y, yes_words, trials = self._successes(column, out_of, raw, kinds, keep)
        else:
            y, yes_words = self._outcome_values(column, outcome, raw[column][keep], kinds[column])
        if time is not None:
            if kinds[time] != "number":
                raise SimplydataError(f'time= needs "{time}" to hold numbers (the time each row was followed).')
            exposure = raw[time][keep].astype(float)
            if np.any(exposure <= 0):
                raise SimplydataError(f'time= needs times above 0 in "{time}"; {int((exposure <= 0).sum())} are 0 '
                                      "or below.")
        data = {name: raw[name][keep] for name in variables}
        levels = {}
        for name in variables:
            if kinds[name] == "group":
                found = self._group_levels(name, data[name])
                if len(found) < 2:
                    which = f' ("{_label(found[0])}")' if found else ""
                    raise SimplydataError(f'The group column "{name}" has only one group{which} in the rows used, so '
                                          "it cannot explain anything. Leave it out of using=.")
                levels[name] = found
        bases = None
        if splines:
            from .models_extra import spline_basis

            placed = (grouping or {}).get("knot_values") or {}
            bases = {name: spline_basis(data[name], knots, name, placed.get(name)) for name, knots in splines.items()}
        X, labels, owner, parts_of = _design(data, kinds, levels, terms, bases)
        p = X.shape[1]
        if n <= p:
            raise SimplydataError(f"{step}() needs more rows ({n}) than values to estimate ({p}). "
                                  "Use fewer columns in using=, or groups with more rows.")
        if np.linalg.matrix_rank(X) < p:
            raise SimplydataError(self._rank_problem(X, labels))
        given_kind = kind
        kind, groups = (given_kind or KINDS[outcome]), None
        if grouped_by is not None:
            kind = "mixed" if outcome == "numbers" else "glmm"
            groups = np.array(_labels_apart(grouped_by, raw[grouped_by][keep]), dtype=object)
            if len(set(groups.tolist())) < 2:
                raise SimplydataError(f'grouped_by="{grouped_by}" needs at least 2 groups.')
            self._need_statsmodels()
            if kind == "glmm" and outcome == "counts" and (y == y[0]).all():
                raise SimplydataError(f'Every count in "{column}" is the same ({_num(y[0])}) in the rows used, so there is '
                                      "nothing for grouped_by= to tell apart.")
        model = dict(kind=kind, X=X, y=y, labels=labels, owner=owner, parts_of=parts_of, terms=terms, levels=levels,
                     kinds=kinds, n=n, yes_words=yes_words, groups=groups, keep=keep, outcome=outcome,
                     variables=variables, column=column, time=time, out_of=out_of, link=link, data=data,
                     weights=weights, splines=splines)
        grouping = dict(grouping or {})
        if grouped_by is not None and grouping:
            if grouping.get("effects") == "for the whole population":
                if link is not None and outcome != "yes or no":
                    raise SimplydataError(f'link="{link}" cannot be used with effects="for the whole population" '
                                          '(GEE): R geepack has no such link for counts (or does not find a start '
                                          'for it). The mixed model (the default effects="for the average group") '
                                          'takes it.')
                kind = model["kind"] = "gee"
            slopes = grouping.get("slopes") or []
            grouping["slope_cols"] = [labels.index(name) for name in slopes]
            if grouping.get("inner"):
                grouping["inner_groups"] = np.array(_labels_apart(grouping["inner"], raw[grouping["inner"]][keep]), dtype=object)
            if grouping.get("crossed"):
                grouping["crossed_groups"] = np.array(_labels_apart(grouping["crossed"], raw[grouping["crossed"]][keep]),
                                                      dtype=object)
                if len(set(grouping["crossed_groups"].tolist())) < 2:
                    raise SimplydataError(f'crossed_with="{grouping["crossed"]}" needs at least 2 groups.')
            grouping.update(model=model, outcome=outcome, tested=self._tested_terms(terms, owner))
            model["grouping"] = {key: value for key, value in grouping.items() if key != "model"}
            if kind == "gee" and grouping["corr"] in STATSMODELS_ONLY_STRUCTURES:
                self._check_gee_structure(model, grouping, grouped_by)
        if kind in ("mixed", "glmm"):
            self._check_group_sizes(grouped_by, groups, grouping.get("inner"), grouping.get("inner_groups"), n)
            if grouping.get("crossed_groups") is not None:
                self._check_group_sizes(grouping["crossed"], grouping["crossed_groups"], None, None, n)
        if not fit:
            return model
        try:
            model["fit"] = self._fit_one(kind, X, y, groups, family="binomial" if outcome == "yes or no" else "poisson",
                                         exposure=exposure, trials=trials, link=link, grouping=grouping,
                                         weights=weights)
        except SimplydataError as error:
            if kind != "gee" or grouping.get("corr") not in STATSMODELS_ONLY_STRUCTURES or "For example" in str(error):
                raise
            raise SimplydataError(str(error) + "\nFor example, " + _call_example(
                column, variables, outcome=None if outcome == "numbers" else outcome, grouped_by=grouped_by,
                effects="for the whole population")) from None
        return model

    def _check_ordinal_gee(self, column, using, outcome, grouped_by, inner, grouping, in_order):
        """statsmodels batch 7, 7.4: outcome="ordered groups" with grouped_by= and effects="for the whole population"
        is statsmodels OrdinalGEE; the rest of the combinations stop here, each with a call that works."""
        population = grouping.get("effects") == EFFECTS[1]
        if in_order is None and outcome == "groups":  # the order to fill in: the groups as found, sorted
            found = [v for v in self._frame[column].unique().to_list() if not _missing(v)]
            if found and all(isinstance(v, str) for v in found):
                in_order = sorted(found)
        ordered = dict(outcome="ordered groups", in_order=in_order)
        example = "\nFor example, " + _call_example(column, using, **ordered, grouped_by=grouped_by,
                                                    effects="for the whole population")
        if outcome == "groups":
            raise SimplydataError(
                'outcome="groups" with grouped_by= cannot be fitted yet. Its GEE, statsmodels NominalGEE, leaves the '
                "links between the groups out of the derivative it solves and builds its standard errors from (on R "
                "geepack's koch data they come out less than half the size they should be), so simplydata does not "
                "give them; and there is no mixed model for groups. When the groups have an order, outcome=\"ordered "
                'groups" with effects="for the whole population" works (statsmodels OrdinalGEE): give the order, lowest first, in in_order=. Without grouped_by=, '
                'outcome="groups" is the multinomial model (statsmodels MNLogit).' + example
                # follow-ups 2026-12-03 (7.4 stays refused): the other way, for groups without an order
                + '\nFor groups without an order, the multinomial model without grouped_by= (statsmodels MNLogit) '
                "takes every row as independent: robust_errors= does not go with outcome=\"groups\", so its standard "
                f'errors do not allow for the "{grouped_by}" groups and may be too small when rows of a group are '
                "alike.\nFor example, " + _call_example(column, using, outcome="groups"))
        if not population:
            raise SimplydataError(
                'outcome="ordered groups" with grouped_by= is fitted as GEE (statsmodels OrdinalGEE), effects for the '
                'whole population: add effects="for the whole population" (there is no mixed model for ordered '
                "groups yet)." + example)
        if inner is not None:
            raise SimplydataError(
                'outcome="ordered groups" with GEE takes one column in grouped_by= (statsmodels OrdinalGEE has no '
                "groups inside groups)." + "\nFor example, " + _call_example(column, using, **ordered,
                                                                             grouped_by=grouped_by,
                                                                             effects="for the whole population"))
        if grouping["corr"] not in ("exchangeable", "independence"):
            raise SimplydataError(
                'outcome="ordered groups" with GEE takes within_groups="alike" (the default: one odds ratio for every '
                'pair of rows in a group, statsmodels GlobalOddsRatio) or "independent" (statsmodels '
                "OrdinalIndependence)." + example)

    @staticmethod
    def _check_gee_structure(model, grouping, grouped_by):
        """statsmodels batch 7: the GEE structures statsmodels fits on its own (each pair its own, by gap in time,
        groups inside groups). Checks out_of= (R geepack's cbind(yes, no), which has none of them), rows_back= against
        the longest group, and the memory the pairs of rows of each group need (the size guard)."""
        from .._memory_guard import need_memory

        corr, groups = grouping["corr"], model["groups"]
        sizes = np.unique(groups.astype(str), return_counts=True)[1]
        longest = int(sizes.max())
        within = {"unstructured": "each pair its own", "stationary": "by gap in time"}.get(corr)
        options = dict(grouped_by=[grouped_by, grouping.get("inner")] if corr == "nested" else grouped_by,
                       effects="for the whole population", within_groups=within)
        if corr == "stationary":
            options["rows_back"] = grouping["rows_back"]
        if model.get("out_of") is not None:
            what = f'within_groups="{within}"' if within else "groups inside groups (a list in grouped_by=)"
            raise SimplydataError(
                f"out_of= with GEE runs R geepack::geeglm(cbind(yes, no) ~ ...), which has no {what}; statsmodels "
                "fits it from one row per try. Turn the counts into one row per try first, or leave out_of= out.\n"
                "For example, " + _call_example(model["column"], model["variables"], outcome="yes or no", **options))
        if corr == "stationary" and grouping["rows_back"] >= longest:
            raise SimplydataError(
                f'rows_back={grouping["rows_back"]} with within_groups="by gap in time": the longest group in '
                f'"{grouped_by}" has {longest} rows, so the longest gap between two of its rows is {longest - 1}; '
                f"rows_back= is 1 to {longest - 1} here.\nFor example, "
                + _call_example(model["column"], model["variables"],
                                outcome=None if model["outcome"] == "numbers" else model["outcome"],
                                **dict(options, rows_back=1)))
        # each group's pairs of rows (statsmodels keeps an n x n matrix for every group of Nested, and the q x q
        # correlations of Unstructured): 8 bytes a pair, three copies
        pairs = float((sizes.astype(float) ** 2).sum()) if corr == "nested" else float(longest) ** 2
        need_memory("explain", 24 * pairs, f"the working correlations of the pairs of rows in each group of "
                                           f'"{grouped_by}" (the longest has {longest} rows)',
                    'Use within_groups="alike" (one correlation for every pair), which needs no pairs kept.')

    @staticmethod
    def _check_group_sizes(grouped_by, groups, inner, inner_groups, n):
        """A mixed model needs fewer groups than rows, as R lme4 checks before fitting ("number of levels of each
        grouping factor must be < number of observations"), for the outer groups and for the inner groups within
        them (R's g:h); statsmodels would otherwise report a group variance that cannot be told apart from the
        rows' own spread."""
        found = len(set(groups.tolist()))
        if found >= n:
            raise SimplydataError(f'grouped_by="{grouped_by}" has {found} groups for {n} rows, so each group has one '
                                  "row and a mixed model cannot tell the groups' spread from the rows' own spread (R "
                                  "lme4 stops here too). Group the rows by a column that some rows share, or leave "
                                  "out grouped_by= when each row stands on its own.")
        if inner_groups is not None:
            pairs = len(set(zip(groups.tolist(), inner_groups.tolist())))
            if pairs >= n:
                raise SimplydataError(f'"{inner}" inside "{grouped_by}" has {pairs} groups for {n} rows, so each '
                                      f'"{inner}" group has one row and a mixed model cannot tell its spread from the '
                                      f"rows' own spread (R lme4 stops here too). Leave \"{inner}\" out: "
                                      f'grouped_by="{grouped_by}".')

    @staticmethod
    def _need_statsmodels():
        try:
            import statsmodels  # noqa: F401
        except ImportError:
            raise SimplydataError('This needs the statsmodels package, which comes with simplydata: pip install --upgrade simplydata') from None

    @staticmethod
    def _rank_problem(X, labels) -> str:
        """Name the columns that can be made exactly from the others, or say that rounding hides their effects."""
        others = X[:, 1:] / np.maximum(np.abs(X[:, 1:]).max(axis=0), np.finfo(float).tiny)
        others = others - others.mean(axis=0)
        size = np.abs(others).max(axis=0)
        if np.all(size > 1e-14) and np.linalg.matrix_rank(others / np.where(size > 0, size, 1)) == others.shape[1]:
            most = np.abs(X[:, 1:]).max(axis=0)
            named = _list_words(_quoted(labels[j + 1]) for j in np.flatnonzero((most == most.max()) | (size < 1e-6)))
            return (f"The model cannot be fitted: the numbers of {named} are too big, or too close together for their "
                    "size, so rounding hides the effects. Give them in another unit, or take their smallest number away "
                    "first, with table.add_column(...).")
        bad = []
        for j in range(1, X.shape[1]):
            others = np.delete(X, j, axis=1)
            coef, *_ = np.linalg.lstsq(others, X[:, j], rcond=None)
            if np.allclose(others @ coef, X[:, j], atol=1e-9 * max(1.0, float(np.abs(X[:, j]).max()))):
                bad.append(labels[j])
        named = _list_words(_quoted(b) for b in bad) if bad else "some columns"
        return (f"The model cannot separate the effects of {named}: one can be made exactly from the others "
                "(for example the same thing measured twice, or a combination of groups with no rows). "
                "Leave one of them out of using=.")

    # ------------------------------------------------------------------ numbers per term
    @staticmethod
    def _coefficients(model):
        """Per model column: estimate, standard error, statistic, df, p and 95 % CI (log scale for ratios)."""
        from scipy import stats

        fit, kind = model["fit"], model["kind"]
        beta = fit["beta"]
        with np.errstate(all="ignore"):  # an effect without an end has no usable error: the notes say so
            se = np.sqrt(np.diag(fit["cov"]))
            stat = beta / se
        if "satt" in fit:  # R lmerTest: Satterthwaite (or Kenward-Roger) t-tests and intervals, each with its own df
            satt = fit["satt"]
            return dict(beta=beta, se=se, stat=stat, p=satt["p"], low=satt["low"], high=satt["high"], name="t",
                        df=satt["df"])
        level = model.get("level", 95)  # interval=: the same rule at that level (statsmodels conf_int(alpha=))
        upper = 0.975 if level == 95 else 0.5 + level / 200
        z = Z95 if level == 95 else float(stats.norm.ppf(upper))
        if kind == "lm" or (kind in ("quasipoisson", "gamma", "quasibinomial") and not fit.get("robust")):
            df = float(fit.get("robust_df", fit["df"]))  # cluster errors: groups - 1, as statsmodels
            p = 2 * stats.t.sf(np.abs(stat), df)
            q = float(stats.t.ppf(upper, df)) if kind == "lm" else z  # quasi-Poisson: R confint.default()
            low, high = beta - q * se, beta + q * se
            name, dfs = "t", np.full(len(beta), df)
        else:
            p = 2 * stats.norm.sf(np.abs(stat))
            low, high = beta - z * se, beta + z * se
            name, dfs = "z", np.full(len(beta), math.nan)
        if fit.get("lr_p") is not None:  # p_value_by="likelihood ratio": R drop1(m, test = "LRT") where it gives one
            done = np.isfinite(fit["lr_p"])
            p = np.where(done, fit["lr_p"], p)
            stat = np.where(done, fit["lr_stat"], stat)
            name = np.where(done, "chi-square (likelihood ratio)", name).astype(object)
            dfs = np.where(done, 1.0, dfs)
        if fit.get("intervals") is not None:  # interval_by="profile" (R confint()) or "bootstrap" (SciPy)
            low, high = (np.asarray(v, dtype=float) for v in fit["intervals"])
        return dict(beta=beta, se=se, stat=stat, p=p, low=low, high=high, name=name, df=dfs)

    @staticmethod
    def _tested_terms(terms, owner):
        """(term index, its model columns) for the terms with more than one column that are not part of an
        interaction, as R drop1() picks them."""
        out = []
        for index, term in enumerate(terms):
            columns = np.flatnonzero(owner == index)
            if len(columns) >= 2 and not any(set(term) < set(other) for other in terms):
                out.append((index, [int(c) for c in columns]))
        return out

    @staticmethod
    def _whole_column_tests(model):
        """One test per term with more than one column, as R drop1() (mixed models: Wald chi-square)."""
        from scipy import stats

        terms, owner, kind, fit = model["terms"], model["owner"], model["kind"], model["fit"]
        X, y = model["X"], model["y"]
        out = []
        if "satt" in fit:  # R lmerTest contest(joint = TRUE): an F test with Satterthwaite df per column
            satt = fit["satt"]
            for i, (index, _) in enumerate(model["grouping"]["tested"]):
                out.append(dict(term=" : ".join(terms[index]), name="F", stat=float(satt["f"][i]),
                                df=float(satt["numdf"][i]), df2=float(satt["dendf"][i]), p=float(satt["fp"][i]),
                                test=f"F test ({fit.get('ddf', 'Satterthwaite')})"))
            return out
        if fit.get("robust"):  # the model as a whole: a Wald test of every column but the intercept, robust errors
            slopes = np.arange(1, X.shape[1])
            df2 = float(fit.get("robust_df", fit["df"]))  # cluster errors: groups - 1, as statsmodels f_test()
            if len(slopes):
                b = fit["beta"][slopes]
                chi = float(b @ np.linalg.solve(fit["cov"][np.ix_(slopes, slopes)], b))
                k = len(slopes)
                fit["robust_whole"] = (dict(name="F", stat=chi / k, df=float(k), df2=df2,
                                            p=float(stats.f.sf(chi / k, k, df2))) if kind == "lm" else
                                       dict(name="chi-square", stat=chi, df=float(k), p=float(stats.chi2.sf(chi, k))))
        for index, term in enumerate(terms):
            columns = np.flatnonzero(owner == index)
            if len(columns) < 2 or any(set(term) < set(other) for other in terms):
                continue  # one column (its own t or z test is the same), or part of an interaction, as R drop1()
            label = " : ".join(term)
            k = len(columns)
            if fit.get("robust"):  # as R car::Anova(m, vcov. = sandwich::vcovHC(m, type = "HC3"))
                b = fit["beta"][columns]
                chi = float(b @ np.linalg.solve(fit["cov"][np.ix_(columns, columns)], b))
                if kind == "lm":
                    out.append(dict(term=label, name="F", stat=chi / k, df=float(k), df2=df2,
                                    p=float(stats.f.sf(chi / k, k, df2)), test="Wald F test (robust errors)"))
                else:
                    out.append(dict(term=label, name="chi-square", stat=chi, df=float(k), p=float(stats.chi2.sf(chi, k)),
                                    test="Wald chi-square test (robust errors)"))
                continue
            if kind in ("mixed", "glmm", "gee", "rlm", "rlm-s", "rlm-mm"):
                b = fit["beta"][columns]
                chi = float(b @ np.linalg.solve(fit["cov"][np.ix_(columns, columns)], b))
                out.append(dict(term=label, name="chi-square", stat=chi, df=float(k), p=float(stats.chi2.sf(chi, k)),
                                test="Wald chi-square test"))
                continue
            reduced = np.delete(X, columns, axis=1)
            if kind == "lm":
                rss0 = _least_squares(reduced, y, fit.get("weights"))[3]
                f = ((rss0 - fit["rss"]) / k) / (fit["rss"] / fit["df"])
                out.append(dict(term=label, name="F", stat=f, df=float(k), df2=float(fit["df"]),
                                p=float(stats.f.sf(f, k, fit["df"])), test="F test"))
                continue
            # as R drop1(): the smaller model refitted with the same family (glm.nb: theta held)
            smaller = _glm(reduced, fit.get("endog", y), GLM_FAMILY.get(kind, "poisson"), exposure=fit.get("exposure"),
                           trials=fit.get("trials"), alpha=fit.get("alpha"), link=fit.get("link"),
                           var_weights=fit.get("var_weights"))
            if kind == "logbinomial" and (not smaller.converged or
                                          np.any(np.asarray(smaller.fittedvalues) >= 1 - 1e-9)):
                fit.setdefault("untested", []).append(label)  # the smaller log-binomial model did not converge
                continue
            change = float(smaller.deviance) - fit["deviance"]
            if kind in ("quasipoisson", "gamma", "quasibinomial"):
                f = (change / k) / (fit["deviance"] / fit["df"])  # as R drop1(test = "F")
                out.append(dict(term=label, name="F", stat=f, df=float(k), df2=float(fit["df"]),
                                p=float(stats.f.sf(f, k, fit["df"])),
                                test='drop-one F test, as R drop1(test = "F"), the dispersion taken as deviance / df'))
            else:
                out.append(dict(term=label, name="chi-square", stat=change, df=float(k),
                                p=float(stats.chi2.sf(change, k)), test="likelihood-ratio test"))
        return out

    @staticmethod
    def _effect_name(outcome):
        return RATIO_WORDS.get(outcome, "estimate")  # the plain number is "estimate" in every model result

    def _term_table(self, model, coef, tests, extra=None, more_rows=()):
        """The result table: one row per model column, then one per whole-column test."""
        effect = self._effect_name(model["outcome"])
        if model.get("link"):
            effect = f"estimate ({model['link']} scale)"
        if model.get("thing") == "the chance of yes":
            effect = "risk ratio"
        ratio = effect != "estimate" and not model.get("link")
        ci = f'{model.get("level", 95):g} % CI'
        rows = []
        for j, label in enumerate(model["labels"]):
            if self._is_curve(model, j):  # with_knots=: the curve's own columns mean little; its whole test is below
                continue
            b, low, high = (float(coef["beta"][j]), float(coef["low"][j]), float(coef["high"][j]))
            row = {"term": label}
            if ratio:
                row.update({effect: _exp(b), f"{ci} low": _exp(low), f"{ci} high": _exp(high),
                            f"log {effect}": b})
            else:
                row.update({effect: b, f"{ci} low": low, f"{ci} high": high})
            row.update({"standard error": float(coef["se"][j]),
                        "statistic name": coef["name"] if isinstance(coef["name"], str) else str(coef["name"][j]),
                        "statistic": float(coef["stat"][j]), "degrees of freedom": float(coef["df"][j]),
                        "p-value": float(coef["p"][j])})
            if extra:
                row.update({key: float(values[j]) for key, values in extra.items()})
            rows.append(row)
        for test in tests:
            row = {key: math.nan for key in rows[0]}
            whole = "whole curve" if test["term"] in (model.get("splines") or {}) else "whole column"
            row.update({"term": f"{test['term']} ({whole})", "statistic name": test["name"],
                        "statistic": test["stat"], "degrees of freedom": test["df"], "p-value": test["p"]})
            rows.append(row)
        for more in more_rows:
            row = {key: math.nan for key in rows[0]}
            row.update(more)
            rows.append(row)
        keys = list(dict.fromkeys(k for r in rows for k in r))
        data = {key: [r.get(key, math.nan) for r in rows] for key in keys}
        result = self._new_table(nw.from_dict(data, backend=self._frame.implementation))
        # the fit measures of the printout travel with the result, for show="how well it fits" (not as rows)
        object.__setattr__(result, "_fit_measures", list(model.get("fit_rows") or ()))
        return result

    def _fit_measures_table(self, result):
        """show="how well it fits": the fit measures the printout said, one row each, in the order said (R
        broom::glance(); statsmodels res.rsquared, res.aic ...): "measure", "value", and for the model as a whole its
        test (statistic name, statistic, degrees of freedom, p-value)."""
        measures = getattr(result, "_fit_measures", None)
        if not measures:
            raise SimplydataError('This kind of model gives no fit measures (R squared, AIC, BIC ...) to put in a '
                                  'table, so show="how well it fits" has nothing to give back; the printout says what '
                                  "there is. Leave show= out for the effects.")
        tested = any("statistic" in m for m in measures)
        rows = []
        for m in measures:
            row = {"measure": m["term"], "value": float(m["value"])}
            if tested:
                row.update({"statistic name": m.get("statistic name"), "statistic": m.get("statistic", math.nan),
                            "degrees of freedom": m.get("degrees of freedom", math.nan),
                            "p-value": m.get("p-value", math.nan)})
            rows.append(row)
        data = {key: [r[key] for r in rows] for key in rows[0]}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    # ------------------------------------------------------------------ sentences
    @staticmethod
    def _term_sentence(model, j, beta, low, high, p) -> str:
        column, outcome = model["column"], model["outcome"]
        parts = model["parts_of"][j]
        words = _p_clause(p)
        spread = model.get("standardised") or {}
        ci = f'{model.get("level", 95):g} % CI'
        if spread:  # show="standardised effects": each number column per standard deviation
            return ModelWords._standardised_sentence(model, j, beta, low, high, words)
        has_groups = any(model["kinds"][v] == "group" for v in model["variables"])
        at_base = " and every group column is at its baseline" if has_groups else ""
        if model["labels"][j] == INTERCEPT and model.get("link"):
            return (f"  intercept: {_num(beta)}, on the {model['link']} scale, when every number column is "
                    f"0{at_base}.")
        if model["labels"][j] == INTERCEPT:
            if outcome == "numbers":
                return f'  intercept: {_num(beta)}, the expected "{column}" when every number column is 0{at_base}.'
            what = ("odds of yes" if outcome.startswith("yes or no") else f'expected "{column}"' if
                    outcome == "positive numbers" else "expected count")
            if model.get("thing"):  # risk ratios: the chance of yes
                what = model["thing"].replace("the ", "", 1)
            if model.get("time"):
                what += f' per 1 of "{model["time"]}"'
            return f"  intercept: {_num(_exp(beta))}, the {what} when every number column is 0{at_base}."
        if outcome == "numbers":
            interval = f"{ci} {_num(low)} to {_num(high)}"
            if len(parts) == 1 and parts[0][1] is None:
                name = parts[0][0]
                more = "more" if beta >= 0 else "less"
                return (f'  {name}: each 1 more "{name}" goes with {_num(abs(beta))} {more} "{column}" '
                        f"({interval}); {words}.")
            if len(parts) == 1:
                var, level = parts[0][1]
                way = "higher" if beta >= 0 else "lower"
                return (f'  {var} "{_label(level)}" against "{_label(model["levels"][var][0])}": "{column}" is '
                        f"{_num(abs(beta))} {way} ({interval}); {words}.")
            numbers = [name for name, level in parts if level is None]
            if len(numbers) == 1 and (numbers[0],) not in {tuple(t) for t in model.get("terms") or ()}:
                # "breakfast + hours : breakfast": with no "hours" of its own, R codes the term with every group,
                # so each column is the slope of hours within one group, not a change in it
                name = numbers[0]
                within = " and ".join(f'{level[0]} "{_label(level[1])}"' for _, level in parts if level is not None)
                more = "more" if beta >= 0 else "less"
                return (f'  {name} within {within}: each 1 more "{name}" goes with {_num(abs(beta))} {more} '
                        f'"{column}" ({interval}); {words}.')
            return (f"  {model['labels'][j]} (interaction): {_num(beta)} ({interval}), how much the effect of one "
                    f"changes with the other; {words}.")
        thing = ("the odds of yes" if outcome.startswith("yes or no") else f'the expected "{column}"' if
                 outcome == "positive numbers" else "the expected count")
        if model.get("thing"):
            thing = model["thing"]
        if model.get("link"):  # another link than the default: effects add on that scale
            scale = {"probit": "the probit of yes", "cloglog": "the complementary log-log of yes",
                     "identity": f'the expected "{column}"', "sqrt": "the square root of the expected count",
                     "inverse": f'1 / the expected "{column}"', "log": f'the log of the expected "{column}"',
                     "cauchit": "the cauchit (the Cauchy quantile) of the chance of yes",
                     "log-log": "the log-log of the chance of yes",
                     "log of one minus": "the log of one minus the chance of yes (the log of the chance of no)",
                     "negative binomial": "the negative binomial link of the expected count"}[model["link"]]
            interval = f"{ci} {_num(low)} to {_num(high)}"
            if len(parts) == 1 and parts[0][1] is None:
                return (f'  {parts[0][0]}: each 1 more "{parts[0][0]}" changes {scale} by {_num(beta)} ({interval}); '
                        f"{words}.")
            return f"  {model['labels'][j]}: changes {scale} by {_num(beta)} ({interval}); {words}."
        if model.get("time"):
            thing = "the rate (count per time)"
        ratio = _exp(beta)
        interval = interval_words(ci, _exp(low), _exp(high))
        if len(parts) == 1 and parts[0][1] is None:
            name = parts[0][0]
            return f'  {name}: each 1 more "{name}" multiplies {thing} by {_num(ratio)} ({interval}); {words}.'
        if len(parts) == 1:
            var, level = parts[0][1]
            return (f'  {var} "{_label(level)}" against "{_label(model["levels"][var][0])}": {thing} is '
                    f"{_num(ratio)} times as high ({interval}); {words}.")
        return (f"  {model['labels'][j]} (interaction): {_num(ratio)} ({interval}), how many times the effect of one "
                f"is multiplied by the other; {words}.")

    @staticmethod
    def _standardised_sentence(model, j, beta, low, high, words) -> str:
        """A sentence of show="standardised effects": per standard deviation of each number column (and of the
        outcome, for numbers)."""
        column, outcome = model["column"], model["outcome"]
        parts = model["parts_of"][j]
        numbers = outcome == "numbers"
        if model["labels"][j] == INTERCEPT:
            if numbers:
                beta = 0.0 if abs(beta) < 1e-10 else beta  # 0 up to rounding: centred columns
                return (f"  intercept: {_num(beta)} standard deviations, the expected \"{column}\" when every number "
                        "column is at its average (and every group column at its baseline).")
            return (f"  intercept: {_num(_exp(beta))}, when every number column is at its average (and every group "
                    "column at its baseline).")
        thing = ("the odds of yes" if outcome.startswith("yes or no") else f'the expected "{column}"' if
                 outcome == "positive numbers" else "the expected count")
        if len(parts) == 1 and parts[0][1] is None:
            who = f'each 1 standard deviation more "{parts[0][0]}"'
        elif len(parts) == 1:
            var, level = parts[0][1]
            who = f'{var} "{_label(level)}" against "{_label(model["levels"][var][0])}"'
        else:
            who = f"{model['labels'][j]} (interaction, per standard deviation of each number column)"
        name = parts[0][0] if len(parts) == 1 and parts[0][1] is None else model["labels"][j]
        ci = f'{model.get("level", 95):g} % CI'
        if numbers:
            more = "more" if beta >= 0 else "less"
            if len(parts) == 1 and parts[0][1] is not None:
                way = "higher" if beta >= 0 else "lower"
                return (f'  {who}: "{column}" is {_num(abs(beta))} standard deviations {way} ({ci} {_num(low)} to '
                        f"{_num(high)}); {words}.")
            return (f'  {name}: {who} goes with {_num(abs(beta))} standard deviations {more} "{column}" ({ci} '
                    f"{_num(low)} to {_num(high)}); {words}.")
        interval = interval_words(ci, _exp(low), _exp(high))
        return f"  {name}: {who} multiplies {thing} by {_num(_exp(beta))} ({interval}); {words}."

    def _print_terms(self, model, coef, rows_text):
        what = {"lm": "effect", "mixed": "effect", "binomial": "odds ratio", "poisson": "rate ratio",
                "quasipoisson": "rate ratio", "negbin": "rate ratio", "gamma": "ratio of averages",
                "glmm": "odds ratio" if model["outcome"] == "yes or no" else "rate ratio",
                "gee": RATIO_WORDS.get(model["outcome"], "effect"), "quasibinomial": "odds ratio",
                "rlm": "effect", "rlm-s": "effect", "rlm-mm": "effect", "riskratio": "risk ratio",
                "logbinomial": "risk ratio"}[model["kind"]]
        if model.get("link"):
            what = f"effect ({model['link']} scale)"
        if model.get("standardised"):
            what = "standardised effect" if model["outcome"] == "numbers" else f"{what} per standard deviation"
        variables = _list_words(_quoted(v) for v in model["variables"])
        print(f'Explaining "{model["column"]}" from {variables} ({rows_text}). Each {what} below holds the other '
              "columns fixed:")
        for j in range(len(model["labels"])):
            if self._is_curve(model, j):
                continue
            print(self._term_sentence(model, j, coef["beta"][j], coef["low"][j], coef["high"][j], coef["p"][j]))
        note = _interaction_note(model)
        if note:
            print(note)

    @staticmethod
    def _is_curve(model, j) -> bool:
        """A column of a natural spline (with_knots=): its own number means little, so it is not printed."""
        return any(part[1] is not None and part[1][0] == CURVE for part in model["parts_of"][j])

    def _report(self, model, pieces, grouped_by):
        """Print everything about one fitted model; gives back (coefficients, whole-column tests). The Method line is
        held back until the fit lines, so that it can name the intervals and tests interval_by= and p_value_by=
        chose (_method_words)."""
        import contextlib

        held = io.StringIO()
        with contextlib.redirect_stdout(held):
            coef, tests = self._report_terms(model, pieces, grouped_by)
        first = True
        for line in held.getvalue().splitlines():
            if first and line.startswith("Method:"):
                line, first = self._method_words(model, line), False
            print(line)
        return coef, tests

    @staticmethod
    def _method_words(model, line) -> str:
        """The model's Method line with the intervals and tests that interval_by= and p_value_by= chose."""
        options = model.get("options") or {}
        interval = options.get("interval", "wald")
        level = model.get("level", 95)
        if level != 95:
            line = line.replace("95 % intervals", f"{level:g} % intervals")
        if interval == "profile":
            line = line.replace(f"Wald {level:g} % intervals", f"profile-likelihood {level:g} % intervals (R confint())")
        elif interval == "bootstrap":
            line = line.replace(f"Wald {level:g} % intervals", f"{level:g} % bootstrap intervals (BCa)")
            if model["kind"] in ("lm",):
                line = line.rstrip(".") + f"; {level:g} % bootstrap intervals (BCa)."
        if interval != "wald":  # the line names only what was used: no confint.default() beside other intervals
            line = line.replace("as R confint.default() and summary()", "as R summary()")
            line = line.replace(" as R confint.default()", "")
        if options.get("likelihood_ratio"):
            line = line.replace(" and z-tests", " and likelihood-ratio tests (Wald z-tests where drop1() gives none)")
        return line

    def _report_terms(self, model, pieces, grouped_by):
        """The printing of _report (see there)."""
        from scipy import stats

        model["fit_rows"] = []  # the fit measures of this printout, in the order they are said
        coef = self._coefficients(model)
        tests = self._whole_column_tests(model)
        fit, kind, n, column = model["fit"], model["kind"], model["n"], model["column"]
        pieces = _r_pieces(pieces, model.get("levels"))
        formula = f"{_r_name(column)} ~ " + " + ".join(pieces)
        offset = f", offset = log({_r_name(model['time'])})" if model.get("time") else ""
        if model.get("out_of"):
            formula = (f"cbind({_r_name(column)}, {_r_name(model['out_of'])} - {_r_name(column)}) ~ "
                       + " + ".join(pieces))
        self._print_terms(model, coef, f"{n} rows")
        curves = {name for name in (model.get("splines") or {})}
        for test in tests:
            extra = f" and {_whole(test['df2'])}" if "df2" in test else ""
            if test["term"] in curves:  # with_knots=: the whole curve, one test
                print(f'  "{test["term"]}" as a curve with {model["splines"][test["term"]]} inner knots: is the curve '
                      f"flat? {test['test']} ({test['name']} = {_num(test['stat'])}, df = {_whole(test['df'])}{extra}); "
                      f"{_p_clause(test['p'], 'the curve were truly flat')}.")
                continue
            print(f'  {test["term"]}, all groups together: {test["test"]} ({test["name"]} = {_num(test["stat"])}, '
                  f"df = {_whole(test['df'])}{extra}); {_p_clause(test['p'], 'the groups truly did not differ')}.")
        for label in fit.get("untested", []):
            print(f'  {label}, all groups together: no test, because the log-binomial model without "{label}" did not '
                  "converge (a predicted chance reaches 1).")
        if curves:
            right = [f"splines::ns({_r_name(x)}, df = {model['splines'][x] + 1})" if x in curves else x
                     for x in pieces]
            formula = formula.split(" ~ ")[0] + " ~ " + " + ".join(right)
        weights_name = (model.get("options") or {}).get("weights_name")
        if weights_name:
            formula += f", weights = {_r_name(weights_name)}"
        if kind == "lm":
            print(f"Method: linear model by least squares, as R lm({formula}).")
        elif kind in ("rlm-s", "rlm-mm"):
            # statsmodels batch 5 (approved by Manish 2026-12-03, 5.2)
            which = ("the S-estimator (statsmodels RLMDetS: Tukey's biweight, breakdown point 0.5, deterministic "
                     "starts on subsets of max(n / 2 + 1, columns + 1) rows)" if kind == "rlm-s" else
                     "the MM-estimator (statsmodels RLMDetSMM: that S fit first, then an M-step with Tukey's biweight "
                     "at 95 % efficiency, the scale kept from the S fit)")
            r_method = ', method = "S"' if kind == "rlm-s" else ""
            print(f"Method: robust regression by {which}, as R robustbase::lmrob({formula}{r_method}): rows far from the "
                  "model are given less weight, and up to half of the rows may be outliers, in the column explained or "
                  "in the using= columns. R lmrob finds its S start from random subsets, statsmodels from fixed ones, so "
                  "the two agree to about 3 digits; R's standard errors come from another formula (a sandwich), "
                  "statsmodels' from Huber's H1. Wald 95 % intervals and z-tests.")
        elif kind == "rlm":
            print(f"Method: robust regression by M-estimation with Huber's weights (k = 1.345, the scale by the median "
                  f"absolute deviation), as R MASS::rlm({formula}) (statsmodels RLM): rows far from the model are "
                  "given less weight, so a few outliers in the column explained pull the effects less. Standard errors "
                  "by Huber's H1 formula; R's summary(rlm) uses a slightly different small-sample correction, so its "
                  "standard errors differ in the third digit. Wald 95 % intervals and z-tests. It does not resist "
                  "unusual values in the using= columns (leverage): table.show_rows_that_pull_model() finds those.")
        elif kind == "riskratio":
            print(f"Method: risk ratios by modified Poisson regression (Zou 2004): a Poisson model for the yes/no "
                  f"column with robust (sandwich, HC0) standard errors, as R glm({formula}, family = poisson) with "
                  f'sandwich::vcovHC(m, type = "HC0") (statsmodels GLM, cov_type="HC0"); {model["yes_words"]}. '
                  "Wald 95 % intervals and z-tests.")
        elif kind == "logbinomial":
            print(f"Method: risk ratios by log-binomial regression, as R glm({formula}, family = binomial(link = "
                  f'"log")); {model["yes_words"]}. Wald 95 % intervals and z-tests, as R confint.default() and '
                  "summary().")
        elif kind == "quasibinomial":
            print(f"Method: quasi-binomial regression, as R glm({formula}, family = quasibinomial): odds ratios with "
                  "standard errors widened for yes counts that vary more than the binomial allows (dispersion "
                  f"{_num(fit['dispersion'])}); {model['yes_words']}. t-tests as R summary(), Wald 95 % intervals as "
                  "R confint.default().")
        elif kind == "binomial" and model.get("link") == "log-log":
            print(f"Method: log-log regression, statsmodels GLM(family=Binomial(link=LogLog())); R's binomial() has no "
                  f'log-log link: it equals R glm(I(1 - y) ~ ..., family = binomial(link = "cloglog")) (the chance '
                  f"of no) with the sign of every effect turned round; {model['yes_words']}. "
                  "Wald 95 % intervals and z-tests.")
        elif kind == "binomial" and model.get("link") == "log of one minus":
            print(f"Method: regression on the log of one minus the chance of yes, statsmodels "
                  f"GLM(family=Binomial(link=LogC())); in R this is glm(I(1 - y) ~ ..., family = binomial(link = "
                  f'"log")), the log of the chance of no; {model["yes_words"]}. Wald 95 % intervals and z-tests.')
        elif kind == "binomial":
            family_text = f'binomial(link = "{model["link"]}")' if model.get("link") else "binomial"
            print(f"Method: {'logistic' if not model.get('link') else model['link']} regression, as R glm({formula}, "
                  f"family = {family_text}); {model['yes_words']}. "
                  "Wald 95 % intervals and z-tests, as R confint.default() and summary().")
        elif kind == "poisson":
            family_text = f'poisson(link = "{model["link"]}")' if model.get("link") else "poisson"
            print(f"Method: Poisson regression, as R glm({formula}, family = {family_text}{offset}). Wald 95 % intervals "
                  "and "
                  "z-tests, as R confint.default() and summary().")
        elif kind == "negbin" and model.get("link") == "negative binomial":
            print(f"Method: negative binomial regression with the negative binomial link, log(alpha mu / (1 + alpha "
                  f"mu)), statsmodels GLM(family=NegativeBinomial(alpha), link=links.NegativeBinomial(alpha)){offset}. "
                  f"The link needs a fixed alpha: alpha = {_num(fit['alpha'])} (theta = {_num(fit['theta'])}) is the one "
                  "statsmodels NegativeBinomial finds with the usual log link (as R MASS::glm.nb()); the same as R "
                  'VGAM::vglm(family = negbinomial.size(size = theta, lmu = "nbcanlink")). Wald 95 % intervals and '
                  "z-tests.")
        elif kind == "negbin":
            print(f"Method: negative binomial regression for counts that vary more than Poisson allows, as R "
                  f"MASS::glm.nb({formula}{offset}) (theta = {_num(fit['theta'])} by maximum likelihood; statsmodels). "
                  "Wald 95 % intervals and z-tests, as R confint.default() and summary().")
        elif kind == "gamma":
            print(f"Method: Gamma regression with a {model.get('link') or 'log'} link for positive, skewed numbers, "
                  f'as R glm({formula}, family = Gamma(link = "{model.get("link") or "log"}")): each effect '
                  f"{'multiplies the average' if not model.get('link') else 'adds on that scale'} (dispersion "
                  f"{_num(fit['dispersion'])}); t-tests as R summary(), Wald 95 % intervals as R confint.default().")
        elif kind == "quasipoisson":
            print(f"Method: quasi-Poisson regression, as R glm({formula}, family = quasipoisson{offset}): Poisson "
                  "rate "
                  f"ratios with standard errors widened for counts that vary more than Poisson allows (dispersion "
                  f"{_num(fit['dispersion'])}); t-tests as R summary(), Wald 95 % intervals as R confint.default().")
        elif kind == "glmm":
            family = fit["family"]
            what = "logistic" if family == "binomial" else "Poisson"
            if model.get("link"):
                what = f"{family} ({model['link']} link)"
            family_text = f'{family}(link = "{model["link"]}")' if model.get("link") else family
            yes = f"; {model['yes_words']}" if model["yes_words"] else ""
            random, own = self._random_words(model, grouped_by)
            print(f'Method: {what} mixed model with {own}, run in R: '
                  f"lme4::glmer({formula}{offset.replace(', offset = ', ' + offset(') + (')' if offset else '')} + "
                  f"{random}, family = {family_text}) with the Laplace approximation{yes}. Wald "
                  "95 % intervals and z-tests, as R summary().")
        elif kind == "gee":
            grouping = model["grouping"]
            corr = grouping["corr"]
            family = {"numbers": "gaussian", "yes or no": "binomial", "counts": "poisson"}[model["outcome"]]
            if model.get("link"):
                family = f'{family}(link = "{model["link"]}")'
            words = {"exchangeable": 'rows in the same group alike ("exchangeable")',
                     "ar1": 'neighbouring rows in a group more alike than distant ones ("AR-1", rows in table order)',
                     "independence": 'rows treated as independent ("independence")'}.get(corr)
            yes = f"; {model['yes_words']}" if model["yes_words"] else ""
            if corr in STATSMODELS_ONLY_STRUCTURES:  # statsmodels batch 7: statsmodels' own structures
                lag = grouping.get("rows_back")
                words, call = {
                    "unstructured": ('each pair of positions in a group with its own correlation ("unstructured", '
                                     "the rows of each group in table order: 1st, 2nd, 3rd ...)",
                                     "Unstructured(), time= the position of each row in its group"),
                    "stationary": (f"rows of a group alike by how many rows apart they are, each gap up to {lag} "
                                   f"row{'s' if lag != 1 else ''} with its own correlation and rows further apart "
                                   'not alike ("stationary", rows in table order)',
                                   f"Stationary(max_lag={lag}, grid=True)"),
                    "nested": (f'rows of the same "{grouped_by}" alike and rows of the same "{grouping.get("inner")}" '
                               'inside it more alike ("nested")',
                               f'Nested(), dep_data= "{grouping.get("inner")}"')}[corr]
                print(f"Method: generalised estimating equations (GEE) for effects for the whole population, with the "
                      f'rows grouped by "{grouped_by}" and {words}: statsmodels GEE(family={family}, cov_struct='
                      f"{call}){yes}. Robust (sandwich) standard errors, Wald 95 % intervals and z-tests.")
                if corr == "unstructured":
                    print('R geepack::geeglm(corstr = "unstructured") gives slightly different numbers: it scales '
                          "every pair by one variance for all positions, statsmodels by the variance of each "
                          "position.")
            else:
                how = "R geepack itself" if corr == "ar1" or model.get("out_of") else "statsmodels GEE"
                gee_offset = f" + offset(log({_r_name(model['time'])}))" if model.get("time") else ""
                print(f'Method: generalised estimating equations (GEE) for effects for the whole population, with the '
                      f'rows grouped by "{grouped_by}" and {words}, as R geepack::geeglm({formula}{gee_offset}, id = '
                      f"{_r_name(grouped_by)}, family = {family}, corstr = \"{corr}\") ({how}){yes}. Robust "
                      "(sandwich) standard errors, Wald 95 % intervals and z-tests.")
        else:
            random, own = self._random_words(model, grouped_by)
            by_r = " in R" if fit.get("by_r") else ""
            fitter = "lmerTest::lmer" if "satt" in fit else "lme4::lmer"
            print(f'Method: linear mixed model with {own}, fitted by REML{by_r}, as R '
                  f"{fitter}({formula} + {random}).")
        k = model["X"].shape[1] - 1
        if kind == "rlm":
            _measure(model, "scale", fit["scale"])
            print(f"Scale (the typical distance of a row from the model, by the median absolute deviation): "
                  f"{_num(fit['scale'])}.")
        elif kind in ("rlm-s", "rlm-mm"):
            _measure(model, "scale", fit["scale"])
            print(f"Scale (the typical distance of a row from the model, the S-estimator's scale as statsmodels gives "
                  f"it): {_num(fit['scale'])}.")
        elif kind == "riskratio":
            whole = fit.get("robust_whole")
            if k > 0 and whole:
                print(f"The model as a whole (Wald chi-square with robust errors = {_num(whole['stat'])}, df = {k}): "
                      f"{_p_clause(whole['p'], 'none of the columns truly mattered')}.")
        elif kind == "lm":
            y = model["y"]
            r2 = fit["r2"] if "r2" in fit else 1 - fit["rss"] / float(((y - y.mean()) ** 2).sum())
            adj = 1 - (1 - r2) * (n - 1) / fit["df"]
            _measure(model, "R squared", r2)
            _measure(model, "adjusted R squared", adj)
            line = (f"R squared = {r2:.3f} (adjusted {adj:.3f}): the model explains about {round(r2 * 100)} % of the "
                    f'differences in "{column}".')
            if k > 0 and fit.get("robust_whole"):
                whole = fit["robust_whole"]
                _measure(model, "model as a whole", whole["stat"], **{
                    "statistic name": "F", "statistic": float(whole["stat"]), "degrees of freedom": float(k),
                    "p-value": float(whole["p"])})
                line += (f" The model as a whole (Wald F with robust errors = {_num(whole['stat'])}, df = {k} and "
                         f"{whole['df2']:g}): {_p_clause(whole['p'], 'none of the columns truly mattered')}.")
            elif k > 0:
                exact = 1 - r2 == 0  # NIST Wampler1/2: R squared is 1 to the last digit
                if not exact:
                    f = (r2 / k) / ((1 - r2) / fit["df"])
                elif fit["rss"] > 0:  # statsmodels' F, mse_model / mse_resid (centred_tss - ssr): huge, not infinite
                    w = np.ones(len(y)) if fit.get("weights") is None else np.asarray(fit["weights"], dtype=float)
                    tss = float((w * (y - (w * y).sum() / w.sum()) ** 2).sum())
                    f = ((tss - fit["rss"]) / k) / (fit["rss"] / fit["df"])
                else:  # nothing left over at all: statsmodels gives an infinite F with p = 0
                    f = math.inf
                p = float(stats.f.sf(f, k, fit["df"]))
                _measure(model, "model as a whole", f, **{"statistic name": "F", "statistic": float(f),
                                                          "degrees of freedom": float(k), "p-value": p})
                line += f" The model as a whole (F = {_num(f)}, df = {k} and {fit['df']}): {_p_clause(p, 'none of the columns truly mattered')}."
                if exact:
                    line += (" The fit is exact: the model goes through every row (R squared is 1 to the last digit), "
                             "so F is as big as the rounding allows (infinite when nothing at all is left over), "
                             "as statsmodels gives it.")
            print(line)
        elif kind == "gee":
            groups = len(set(model["groups"].tolist()))
            corr = model["grouping"]["corr"]
            line = f'{groups} groups in "{grouped_by}".'
            if corr == "unstructured":  # statsmodels batch 7, 7.1: one correlation per pair of positions
                pairs = fit["pairs"]
                said = []
                for a, b in itertools.combinations(range(pairs.shape[0]), 2):
                    _measure(model, f"working correlation, rows {a + 1} and {b + 1}", pairs[a, b])
                    said.append(f"{a + 1} and {b + 1}: {_num(pairs[a, b])}")
                upper = pairs[np.triu_indices(pairs.shape[0], 1)]
                if len(said) <= 15:
                    line += f" Working correlation between the rows of a group, by position: {'; '.join(said)}."
                else:
                    line += (f" Working correlations between the {len(said)} pairs of positions in a group: from "
                             f"{_num(upper.min())} to {_num(upper.max())} (each one in show=\"how well it fits\").")
            elif corr == "stationary":  # 7.2: one correlation per gap
                said = []
                for gap, value in enumerate(fit["gaps"], start=1):
                    _measure(model, f"working correlation, {gap} row{'s' if gap != 1 else ''} apart", value)
                    said.append(f"{gap} row{'s' if gap != 1 else ''} apart {_num(value)}")
                line += (f" Working correlation between rows of a group, by gap: {'; '.join(said)}; further apart "
                         "0.")
            elif corr == "nested":  # 7.3: statsmodels Nested's variance parts, as its summary() gives them
                inner = model["grouping"]["inner"]
                count = len(set(zip(model["groups"].tolist(), model["grouping"]["inner_groups"].tolist())))
                for name, value in (("variance between groups", fit["between"]),
                                    ("variance between groups inside groups", fit["inner"]),
                                    ("variance within groups", fit["within"])):
                    _measure(model, name, value)
                line = (f'{groups} groups in "{grouped_by}" and {count} groups of "{inner}" inside them. Working '
                        f"variance between them {_num(fit['between'])}, between the \"{inner}\" groups inside them "
                        f"{_num(fit['inner'])}, and within {_num(fit['within'])} (statsmodels Nested, estimated from "
                        "the rows' Pearson residuals).")
            elif corr != "independence":
                _measure(model, "working correlation", fit["alpha"])
                line += f" Working correlation between rows of a group: {_num(fit['alpha'])}."
            if model["outcome"] == "numbers":
                _measure(model, "scale", fit["scale"])
                line += f" Scale (variance) {_num(fit['scale'])}."
            print(line + " The effects are averages over the whole population of groups, not for one group.")
            if groups < 20:
                print(f"Note: only {groups} groups; robust standard errors need many groups (at least 20 or so) and "
                      "may be too small with fewer.")
            if fit.get("trouble"):
                print("Note: statsmodels warned that the fit did not settle fully; check the results.")
            if fit.get("projected"):
                print("Note: statsmodels warned that the working covariance of some groups was not positive "
                      "semi-definite and had to be projected during the fit: the effects rest on an adjusted working "
                      'covariance and can differ a lot from those of within_groups="alike" or "independent". Compare '
                      "them.")
        elif kind == "glmm":
            groups = len(set(model["groups"].tolist()))
            scale = model.get("link") or ("log-odds" if fit["family"] == "binomial" else "log")
            crossed = (model.get("grouping") or {}).get("crossed")
            if _split_unknown(model):
                second = crossed or model["grouping"]["inner"]
                both = fit["between"] + (fit["crossed"] if crossed else fit["inner"])
                print(_one_grouping(groups, grouped_by, second) + f" {_num(both)} (on the {scale} scale).")
            elif crossed:
                count = len(set(model["grouping"]["crossed_groups"].tolist()))
                print(f'{groups} groups in "{grouped_by}" and {count} in "{crossed}" ({_meeting(model, grouped_by, crossed)}). '
                      f'Variance between the "{grouped_by}" groups '
                      f'{_num(fit["between"])}, between the "{crossed}" groups {_num(fit["crossed"])} (on the {scale} '
                      "scale).")
                if count < 5:
                    print(f'Note: only {count} groups in "{crossed}"; with fewer than 5 its variance is poorly '
                          "estimated.")
            elif fit.get("inner") is not None:
                inner = model["grouping"]["inner"]
                print(f'{groups} groups in "{grouped_by}". Variance between them {_num(fit["between"])}, and between '
                      f'the "{inner}" groups inside them {_num(fit["inner"])} (on the {scale} scale).')
            else:
                print(f'{groups} groups in "{grouped_by}". Variance between groups {_num(fit["between"])} (on the '
                      f"{scale} scale).")
            self._print_slopes(model, scale)
            from .models_more import endless_note

            what = "the odds ratio" if fit["family"] == "binomial" else "the rate ratio"
            for note in (_no_variance_note(model, grouped_by),
                         endless_note(model, fit["beta"], np.sqrt(np.abs(np.diag(fit["cov"]))), what)):
                if note:
                    print(note)
            if groups < 5:
                print(f"Note: only {groups} groups; with fewer than 5 the variance between groups is poorly estimated.")
            if fit["trouble"]:
                print("Note: R lme4 warned that the fit did not settle fully; check the results or use fewer columns.")
        elif kind != "mixed":
            null = fit["null_deviance"]
            _measure(model, "residual deviance", fit["deviance"])
            _measure(model, "deviance with no columns", null)
            if fit.get("alpha") is not None and kind == "negbin":
                _measure(model, "dispersion (alpha)", fit["alpha"])
            line = (f"Residual deviance {_num(fit['deviance'])} on {fit['df']} df (with no columns: {_num(null)} on "
                    f"{n - 1} df).")
            if k > 0 and fit.get("robust_whole"):
                whole = fit["robust_whole"]
                _measure(model, "model as a whole", whole["stat"], **{
                    "statistic name": "chi-square", "statistic": float(whole["stat"]), "degrees of freedom": float(k),
                    "p-value": float(whole["p"])})
                line += (f" The model as a whole (Wald chi-square with robust errors = {_num(whole['stat'])}, df = {k}): "
                         f"{_p_clause(whole['p'], 'none of the columns truly mattered')}.")
            elif kind not in ("quasipoisson", "gamma", "quasibinomial") and k > 0:
                change = null - fit["deviance"]
                p = float(stats.chi2.sf(change, k))
                _measure(model, "model as a whole", change, **{
                    "statistic name": "chi-square", "statistic": float(change), "degrees of freedom": float(k),
                    "p-value": p})
                line += (f" The model as a whole (likelihood-ratio chi-square = {_num(change)}, df = {k}): "
                         f"{_p_clause(p, 'none of the columns truly mattered')}.")
            print(line)
        else:
            between, within = fit["between"], fit["within"]
            _measure(model, "variance between groups", between)
            _measure(model, "variance within groups", within)
            icc = between / (between + within)
            groups = len(set(model["groups"].tolist()))
            crossed = (model.get("grouping") or {}).get("crossed")
            if _split_unknown(model):
                second = crossed or model["grouping"]["inner"]
                both = between + (fit["crossed"] if crossed else fit["inner"])
                print(_one_grouping(groups, grouped_by, second) + f" {_num(both)}, and within {_num(within)}: about "
                      f'{round(both / (both + within) * 100)} % of the differences in "{column}" that the columns do not '
                      "explain lies between the groups.")
            elif crossed:
                count = len(set(model["grouping"]["crossed_groups"].tolist()))
                total = between + fit["crossed"] + within
                print(f'{groups} groups in "{grouped_by}" and {count} in "{crossed}" ({_meeting(model, grouped_by, crossed)}). '
                      f'Variance between the "{grouped_by}" groups '
                      f"{_num(between)}, between the \"{crossed}\" groups {_num(fit['crossed'])}, and within "
                      f"{_num(within)}: about {round(between / total * 100)} % of the differences in \"{column}\" "
                      f'that the columns do not explain lies between the "{grouped_by}" groups and '
                      f'{round(fit["crossed"] / total * 100)} % between the "{crossed}" groups.')
                if count < 5:
                    print(f'Note: only {count} groups in "{crossed}"; with fewer than 5 its variance is poorly '
                          "estimated.")
            elif fit.get("inner") is not None:
                inner = model["grouping"]["inner"]
                total = between + fit["inner"] + within
                print(f'{groups} groups in "{grouped_by}". Variance between them {_num(between)}, between the "{inner}" '
                      f"groups inside them {_num(fit['inner'])}, and within {_num(within)}: about "
                      f'{round(between / total * 100)} % of the differences in "{column}" that the columns do not '
                      f'explain lies between the "{grouped_by}" groups and {round(fit["inner"] / total * 100)} % '
                      f'between the "{inner}" groups inside them.')
            elif (model.get("grouping") or {}).get("slopes"):
                print(f'{groups} groups in "{grouped_by}". Variance of the starting levels between groups '
                      f"{_num(between)} (where the number columns are 0), within groups {_num(within)}.")
            else:
                print(f'{groups} groups in "{grouped_by}". Variance between groups {_num(between)}, within groups '
                      f'{_num(within)}: about {round(icc * 100)} % of the differences in "{column}" that the columns '
                      f"do not explain lies between the groups (intraclass correlation, ICC = {icc:.3f}).")
            self._print_slopes(model, None)
            if fit.get("ddf") == "Kenward-Roger":
                print("P-values: t-tests with Kenward-Roger degrees of freedom and standard errors and their 95 % "
                      'intervals, run in R (lmerTest contest(ddf = "Kenward-Roger"), with pbkrtest vcovAdj()). They '
                      "are safer than Wald z-tests when there are few groups. Kenward and Roger (1997) also adjust the "
                      "standard errors for the uncertainty in the estimated variances. The method needs a REML fit, "
                      "and explain() always fits by REML.")
            elif "satt" in fit:
                print("P-values: t-tests with Satterthwaite degrees of freedom and their 95 % intervals, run in R "
                      "(lmerTest contest()); safer than Wald z-tests when there are few groups.")
            else:
                print("P-values: Wald z-tests, with Wald 95 % intervals (standard errors as R vcov(), intervals as R "
                      'confint(method = "Wald")); p_value_by="satterthwaite" gives Satterthwaite t-tests (R '
                      "lmerTest) instead, which give slightly larger p-values when there are few groups.")
            note = _no_variance_note(model, grouped_by)
            if note:
                print(note)
            if groups < 5:
                print(f"Note: only {groups} groups; with fewer than 5 the variance between groups is poorly estimated.")
            if fit["trouble"]:
                fitter = "R lme4" if fit.get("by_r") else "statsmodels"
                print(f"Note: the fit did not settle fully ({fitter} warned about convergence); check the results "
                      "or use fewer columns.")
        print(self._fit_block(model))
        _measure(model, "rows", n)  # the rows the model used, last of the fit measures (statsmodels res.nobs)
        for line in self._option_lines(model):
            print(line)
        if fit.get("robust") and kind != "riskratio":
            sandwich, column, groups = fit.get("robust_how", ("HC3", None, None))
            tests_words = "t-tests" if kind == "lm" else "z-tests"
            if fit.get("robust_statsmodels"):  # the batch 4 links: statsmodels GLM's own sandwich
                level = f'{model.get("level", 95):g} % intervals'
                if sandwich == "cluster":
                    print(f'Instead of the usual standard errors: errors that allow rows of the same "{column}" to be '
                          f'alike ({groups} groups; statsmodels GLM fit(cov_type="cluster"), the sandwich with its '
                          f"small-sample correction): z-tests and {level}. The effects themselves do not change.")
                else:
                    print('Instead of the usual standard errors: robust (sandwich) errors, statsmodels GLM fit(cov_type='
                          '"HC0"), the sandwich statsmodels has for a GLM (asked for HC1, HC2 or HC3 it gives these same '
                          f"numbers): z-tests and {level}. The effects themselves do not change. R "
                          "sandwich::vcovHC() works from the expected information instead, so with a link other than "
                          "the family's usual one its errors can differ a little.")
            elif sandwich in ("HAC", "two-way", "hac-panel"):
                for line in _time_robust_lines(sandwich, column, groups, fit.get("robust_lag"), fit.get("robust_df"),
                                               fit.get("robust_gaps", 0), fit.get("robust_shortest")):
                    print(line)
            elif sandwich == "cluster":
                if kind == "lm":
                    df = round(fit["robust_df"])
                    print(f'Instead of the usual standard errors: errors that allow rows of the same "{column}" to be '
                          f"alike (cluster-robust, {groups} groups), statsmodels {_ls_name(fit)}(cov_type=\"cluster\", "
                          f"use_t=True): t-tests and 95 % intervals with {groups} - 1 = {df} degrees of freedom, as "
                          f"statsmodels gives them and Cameron and Miller (2015) advise with few groups (R "
                          f"sandwich::vcovCL(m, cluster = ~{column}) with lmtest::coeftest() and coefci(), df = {df}). "
                          "The effects themselves do not change.")
                else:
                    print(f'Instead of the usual standard errors: errors that allow rows of the same "{column}" to be '
                          f"alike (cluster-robust, {groups} groups), as R sandwich::vcovCL(m, cluster = ~{column}) with "
                          f"lmtest::coeftest() and coefci() (R sandwich itself): {tests_words} and 95 % intervals. The "
                          "effects themselves do not change.")
                if groups < 20:
                    print(f"Note: only {groups} groups in \"{column}\"; cluster-robust errors need many groups (20 to 50 "
                          "or more) and can be too small with fewer.")
            else:
                how = f"statsmodels {_ls_name(fit)}(cov_type=\"{sandwich}\")" if kind == "lm" else "R sandwich itself"
                print(f"Instead of the usual standard errors: robust ones (sandwich, {sandwich}), as R "
                      f"sandwich::vcovHC(m, type = \"{sandwich}\") with lmtest::coeftest() and coefci() ({how}): "
                      f"{tests_words} and 95 % intervals that stay right when the spread is not the same everywhere. "
                      "The effects themselves do not change.")
        for note in self._model_notes(model):
            print(note)
        self._closing(coef["p"][1:])
        return coef, tests

    @staticmethod
    def _fit_block(model) -> str:
        """How well the model fits: an R squared and AIC and BIC, each as R gives them (R squared, McFadden's
        pseudo R squared, or Nakagawa's R squared for mixed models)."""
        import statsmodels.api as sm
        from statsmodels.tools import eval_measures as measures

        from .models_more import PSEUDO_WORDS, fit_line

        kind, fit, n, p = model["kind"], model["fit"], model["n"], model["X"].shape[1]
        if model.get("standardised"):
            return ("How well it fits: on z-scores the AIC and BIC are not those of the model on the columns' own "
                    "scale, so they are left out; explain() without show= gives them (compare_models compares models).")
        w = (model["fit"] or {}).get("weights")
        if kind == "binomial" and w is not None and np.any(np.asarray(w) != np.round(np.asarray(w))):
            return ("How well it fits: with weights that are not whole numbers a yes/no model has no log-likelihood "
                    "that R and statsmodels agree on (R rounds the weights as numbers of tries), so no AIC, BIC or "
                    "pseudo R squared is printed.")
        if kind == "quasipoisson":
            return "Quasi-Poisson has no likelihood, so there is no AIC, BIC or pseudo R squared (as R)."
        if kind == "quasibinomial":
            return "Quasi-binomial has no likelihood, so there is no AIC, BIC or pseudo R squared (as R)."
        if kind == "rlm":
            return "How well it fits: Huber's robust regression has no likelihood or R squared to compare (as R MASS::rlm())."
        if kind in ("rlm-s", "rlm-mm"):
            return ("How well it fits: robust regression has no likelihood to compare, and simplydata gives no R squared "
                    "for it (R robustbase::lmrob() gives a robust R squared, which simplydata does not report).")
        if kind == "riskratio":
            return ("How well it fits: the Poisson model is used only to find risk ratios; it is not a model of the "
                    "chance of yes, so it has no AIC, BIC or pseudo R squared to report.")
        if kind == "gee":
            return "GEE has no likelihood, so there is no AIC, BIC or R squared."
        start, which, method = "", "", ""
        if kind == "glmm":
            aic, bic, nakagawa = fit["aic"], fit["bic"], fit.get("nakagawa")
        else:
            if kind == "lm":
                llf, k = fit["loglik"], p + 1  # sigma counts, as R logLik()
            elif kind == "gamma":  # as R logLik() of a Gamma glm: the dispersion taken as deviance / n, one more value
                w = fit.get("weights")
                if w is None:
                    llf = float(sm.families.Gamma().loglike(model["y"], np.asarray(fit["fitted"], dtype=float),
                                                            scale=fit["deviance"] / n))
                else:  # with weights R takes deviance / sum(weights) and weights each row's log-likelihood
                    llf = float(sm.families.Gamma().loglike(model["y"], np.asarray(fit["fitted"], dtype=float),
                                                            freq_weights=w, scale=fit["deviance"] / float(np.sum(w))))
                k = p + 1
            elif kind == "mixed":  # the REML log-likelihood, with the variances counted, as R logLik() of lmer
                llf = fit["loglik"]
                k = fit.get("values") or p + (3 if fit.get("inner") is not None else 2)
                which = " of the REML fit"
            else:  # yes or no, counts, negative binomial (theta counts)
                llf, k = fit["loglik"], p + (1 if kind == "negbin" else 0)
                start, method = PSEUDO_WORDS["mcfadden"]
                start = start.format(v=f"{1 - llf / fit['llnull']:.3f}")
                if kind == "binomial" and fit.get("trials") is None and fit.get("weights") is None and \
                        fit.get("result") is not None:  # yes/no rows: Nagelkerke's and Tjur's too
                    from .models_extra import other_pseudo

                    nagelkerke, tjur = other_pseudo(fit["result"], model["y"])
                    start = (f"{start}; other pseudo R squared: Nagelkerke {nagelkerke:.3f}, Tjur {tjur:.3f} (each "
                             "measures something different; none is a share explained)")
                    method = (f"{method}; Nagelkerke's (Cox-Snell's, from statsmodels, scaled to reach 1) and "
                              "Tjur's (the average chance among yes minus among no) as R performance::r2_nagelkerke() "
                              "and r2_tjur()")
            aic, bic = float(measures.aic(llf, n, k)), float(measures.bic(llf, n, k))
            nakagawa = fit.get("nakagawa")
            if kind == "mixed" and nakagawa is None:  # random intercepts: R performance::r2_nakagawa() itself
                from .._r import RMissing
                from .models_r import nakagawa_r

                try:
                    nakagawa = nakagawa_r(model)
                except RMissing:
                    _measure(model, "AIC", aic)
                    _measure(model, "BIC", bic)
                    return (fit_line({"aic": aic, "bic": bic}, which=which) + "\nThe R squared is left out: for "
                            'mixed models it comes from R performance (needs R: pip install "simplydata[r]").')
                except SimplydataError:  # R itself stopped (the refit or performance): no R squared, said plainly
                    nakagawa = None
        if kind in ("glmm", "mixed"):
            if nakagawa is not None and len(nakagawa) == 2 and np.all(np.isfinite(nakagawa)):
                start = (f"R squared {nakagawa[1]:.3f} from the columns alone and {nakagawa[0]:.3f} with the groups "
                         "too")
                method = ("Nakagawa's R squared for mixed models (marginal: the columns alone; conditional: with the "
                          "groups) as R performance::r2_nakagawa()")
            else:
                start = "no R squared for this model"
                method = "R performance::r2_nakagawa() cannot give one for it"
            if nakagawa is not None and len(nakagawa) == 2 and np.all(np.isfinite(nakagawa)):
                _measure(model, "R squared from the columns alone", nakagawa[1])
                _measure(model, "R squared with the groups", nakagawa[0])
        elif kind != "lm" and fit.get("llnull"):
            _measure(model, "pseudo R squared", 1 - llf / fit["llnull"])
        _measure(model, "AIC", aic)
        _measure(model, "BIC", bic)
        return fit_line({"aic": aic, "bic": bic}, start=start, which=which, method=method)

    @staticmethod
    def _random_words(model, grouped_by):
        """The R random-effects term and its words: (1 | g), or (1 + x | g) with own slopes."""
        slopes = (model.get("grouping") or {}).get("slopes") or []
        inner = (model.get("grouping") or {}).get("inner")
        crossed = (model.get("grouping") or {}).get("crossed")
        if crossed:
            first, words = ModelWords._random_words(dict(model, grouping={"slopes": slopes}), grouped_by)
            return (f"{first} + (1 | {_r_name(crossed)})",
                    f'{words}, and its own starting level for each "{crossed}" (crossed with "{grouped_by}")')
        if inner:
            return (f"(1 | {_r_name(grouped_by)}/{_r_name(inner)})",
                    f'its own starting level for each "{grouped_by}" and for each "{inner}" inside it')
        if not slopes:
            return f"(1 | {_r_name(grouped_by)})", f'a random intercept (its own starting level) for each "{grouped_by}"'
        named = _list_words(_quoted(s) for s in slopes)
        return (f"(1 + {' + '.join(_r_name(s) for s in slopes)} | {_r_name(grouped_by)})",
                f'its own starting level and its own slope for {named} for each "{grouped_by}"')

    @staticmethod
    def _print_slopes(model, scale):
        """The variance of each own slope and the correlations, when there are own slopes."""
        slopes = (model.get("grouping") or {}).get("slopes") or []
        parts = model["fit"].get("parts")
        if not slopes or not parts:
            return
        on = f" (on the {scale} scale)" if scale else ""
        pieces = [f'"{name}" {_num(v)}' for name, v in zip(slopes, parts["variances"][1:])]
        line = f"Variance of the own slopes between groups{on}: {_list_words(pieces)}."
        if parts["correlations"]:
            line += (" Correlation of starting level and slope: "
                     + ", ".join(_num(c) for c in parts["correlations"]) + ".")
        print(line)
        about_0 = 1e-8 * (model["fit"].get("within") or 1)  # R isSingular(): a spread below 1e-4 of the spread within
        crossed = model["grouping"].get("crossed")
        one_end = any(abs(c) > 0.99 for c in parts["correlations"])
        if crossed and model["fit"].get("singular") and model["fit"]["crossed"] <= about_0:
            print(f'Note: the variance between the groups in "{crossed}" is about 0 (R calls this a singular fit): they cannot be '
                  "told apart by these data; the model without crossed_with= may be enough.")
            slopes_too = one_end or min(parts["variances"]) <= about_0
        else:
            slopes_too = one_end or model["fit"].get("singular")
        if slopes_too:
            print("Note: a correlation of about 1 or -1, or a variance of about 0 (R calls this a singular fit), "
                  "means the data cannot tell the slopes apart; the model without own_slope_for= may be enough.")

    @staticmethod
    def _closing(p_values):
        if any(p >= 0.05 for p in p_values):
            print("A large p-value does not show that there is no effect, only that the data cannot tell. "
                  "A link does not show that one thing causes the other.")
        else:
            print("A link does not show that one thing causes the other.")

    @staticmethod
    def _model_notes(model) -> list[str]:
        notes = []
        kind, fit, n = model["kind"], model["fit"], model["n"]
        X, labels = model["X"], model["labels"]
        effects = X.shape[1] - 1
        if kind == "lm":
            residuals = model["y"] - fit["fitted"]
            if fit.get("weights") is not None:  # the weighted residuals, as R plot(lm) shows them
                residuals = residuals * np.sqrt(fit["weights"])
            for note in _shape_notes([(None, residuals)], what="the residuals (distances from the model)"):
                notes.append(note.replace('a safer test here: based_on="ranks".',
                                          "the p-values and confidence intervals may be off."))
        if kind == "binomial":
            trials = fit.get("trials")
            total = len(model["y"]) if trials is None else float(np.sum(trials))
            events = int(min(model["y"].sum(), total - model["y"].sum()))
            if effects and events / effects < ROWS_PER_EFFECT:
                notes.append(f"Note: only {events} rows in the smaller of yes and no for {_effects(effects)}; with "
                             f"fewer than {ROWS_PER_EFFECT} per effect the results are unstable. Use fewer columns.")
            mu = fit["fitted"]
            if np.any(mu < 1e-8) or np.any(mu > 1 - 1e-8) or not fit["converged"]:
                notes.append("Note: some rows are predicted as certainly yes or certainly no (complete separation; R "
                             'warns "fitted probabilities numerically 0 or 1 occurred"), so the odds ratios and their '
                             "intervals cannot be trusted. Use fewer columns or merge groups.")
            if trials is not None and fit["df"] > 0 and fit["deviance"] / fit["df"] > OVERDISPERSION:
                notes.append(f"Note: the yes counts vary more than the binomial allows (residual deviance / df = "
                             f"{_num(fit['deviance'] / fit['df'])}, above {OVERDISPERSION}), so the intervals are too "
                             'narrow and the p-values too small. Safer: outcome="yes or no (overdispersed)" '
                             "(quasi-binomial).")
            share = float(model["y"].sum()) / total
            if not model.get("link") and trials is None and fit.get("weights") is None and share > COMMON_YES_SHARE:
                from .models_extra import common_yes_note

                options = model.get("options") or {}
                can_show = (not fit.get("robust") and options.get("interval", "wald") == "wald"
                            and not options.get("likelihood_ratio") and not model.get("splines")
                            and options.get("test_type") is None and not model.get("standardised"))
                notes.append(common_yes_note(share, can_show))
        elif kind in ("riskratio", "logbinomial"):  # yes or no as risk ratios: the rarer answer counts, as above
            events = int(min(model["y"].sum(), len(model["y"]) - model["y"].sum()))
            if effects and events / effects < ROWS_PER_EFFECT:
                notes.append(f"Note: only {events} rows in the smaller of yes and no for {_effects(effects)}; with "
                             f"fewer than {ROWS_PER_EFFECT} per effect the results are unstable. Use fewer columns.")
            if _no_end(X, fit["fitted"]):
                notes.append("Note: some rows are predicted as certainly no (complete separation, such as a group "
                             "without a single yes), so the risk ratios, their intervals and their p-values cannot be "
                             "trusted. Use fewer columns or merge groups.")
        elif kind == "poisson":  # a Poisson model's information grows with the counts, not with the rows (chapter 10)
            events = int(np.sum(model["y"]))
            if effects and events / effects < ROWS_PER_EFFECT:
                notes.append(f"Note: the counts add up to only {events} for {_effects(effects)}; with fewer than "
                             f"{ROWS_PER_EFFECT} per effect the results are unstable. Use fewer columns.")
        elif effects and n / effects < ROWS_PER_EFFECT:
            notes.append(f"Note: only {n} rows for {_effects(effects)}; with fewer than {ROWS_PER_EFFECT} rows per "
                         "effect the results are unstable. Use fewer columns.")
        if kind in ("poisson", "quasipoisson", "negbin") and _no_end(X, fit["fitted"]):
            notes.append("Note: the count of some rows is predicted as certainly 0 (complete separation, such as a group "
                         "with only counts of 0), so the rate ratios, their intervals and their p-values cannot be "
                         "trusted. Use fewer columns or merge groups.")
        if kind == "poisson" and fit["df"] > 0:
            ratio = fit["deviance"] / fit["df"]
            if ratio > OVERDISPERSION:
                more = (f"Note: the counts vary more than a Poisson model allows (residual deviance / df = "
                        f"{_num(ratio)}, above {OVERDISPERSION})")
                if fit.get("robust"):
                    notes.append(f"{more}; the robust standard errors allow for that.")
                else:
                    notes.append(f"{more}, so the intervals are too narrow and the "
                                 'p-values too small. Safer: outcome="counts that vary a lot" (negative binomial) or '
                                 'outcome="counts (overdispersed)" (quasi-Poisson).')
        main = [j for j in range(1, X.shape[1]) if len(model["parts_of"][j]) == 1 and not ModelWords._is_curve(model, j)]
        if len(main) >= 2:
            with np.errstate(all="ignore"):
                corr = np.corrcoef(X[:, main], rowvar=False)
            if np.all(np.isfinite(corr)):
                try:
                    vif = np.diag(np.linalg.inv(corr))
                except np.linalg.LinAlgError:
                    vif = np.full(len(main), np.inf)
                high = [(labels[j], v) for j, v in zip(main, vif) if v > VIF_LIMIT]
                if high:
                    named = _list_words(f'"{name}" ({_num(v)})' for name, v in high)
                    notes.append(f"Note: some columns are strongly linked with the others (variance inflation factor "
                                 f"above {VIF_LIMIT:g}: {named}), so their separate effects are hard to tell apart and "
                                 "their intervals are wide. Consider leaving one out.")
        return notes

    # ------------------------------------------------------------------ explain
    @friendly(renamed={"method": "test_method", "test_type": "table_of_tests",
                       "bayesian": ("test_method", {True: "bayesian", False: None}), "smooth_for": "curve_for",
                       "robust": "robust_errors", "seed": "with_seed"})
    def explain(self, column=None, using=None, outcome="numbers", grouped_by=None, empty_cells="leave out", with_seed=1,
                time=None, out_of=None, in_order=None, link=None, table_of_tests=None, own_slope_for=None,
                robust_errors=False, p_value_by="wald", effects="for the average group", within_groups="alike",
                curve_for=None, weights=None, show=None, test_method=None, matched_by=None,
                giving_outliers_less_weight=False, with_knots=None, interval_by="wald", resamples=None,
                crossed_with=None, zero_part_using=None, for_percentile=None, changes_at=None,
                spread_changes_with=None, neighbours_alike_in_order_of=None, through=None, allowing_for=None,
                against=None, interval=95, sides=2, higher=None, lower=None, split_gap_between=None,
                repeats_every=None, rows_back=None, sorted_by=None, spread_power=None, test_whether=None):
        """Explain one column from several others with a model, and say how big each effect is.

        table = sdata.get_example("school")
        table.explain("marks", using=["hours", "breakfast"])

        outcome="numbers" (the default): linear model by least squares (R lm()). outcome="yes or no": logistic
        regression, odds ratios (R glm(family = binomial)). outcome="counts": Poisson regression, rate ratios (R
        glm(family = poisson)). A text column in using= is a group column: each group is compared with the first
        group in sorted order (the baseline), or the first in the order turn_into_categories gave (as R uses the
        order of a factor's levels). "hours * breakfast" adds both columns and their interaction (does the effect of
        hours depend on breakfast?). Prints each effect with its 95 % confidence interval (interval=90 sets the
        level, see below) and p-value in words, and how well the model fits: R squared (numbers), McFadden's pseudo
        R squared (yes or no, counts, groups; for yes or no also Nagelkerke's and Tjur's) or Nakagawa's R squared
        (grouped_by=, R performance, needs R), with AIC and BIC (R AIC(), BIC()). Gives back a table with one row
        per term. A link does not show that one thing causes the other.

        What the answer rests on: every row is a case of its own (rows that belong together, such as the pupils of
        one school in the example, need grouped_by="school"); the column goes up or down with each number column
        along a straight line (for yes or no and counts on the log scale; curve_for= lets it bend); and there are
        enough rows, as a rough guide 10 or more for each column in using=, and for yes or no 10 or more of the
        rarer answer. table.check_model_of(...) helps to look at it.

        Other kinds of columns to explain: outcome="counts that vary a lot": negative binomial (R MASS::glm.nb()).
        outcome="positive numbers": Gamma regression with a log link, for positive, skewed numbers such as times or
        amounts (R glm(family = Gamma(link = "log"))); effects multiply the average. time="years" with counts:
        rates, the count per unit of time (R offset = log(years)). out_of="tries" with outcome="yes or no": the
        column holds the number of yes out of that many tries (R glm(cbind(yes, tries - yes) ~ ..., family =
        binomial)). With out_of=, outcome="yes or no (overdispersed)" is quasi-binomial (R glm(family =
        quasibinomial)), for yes counts that vary more than the binomial allows. outcome="ordered groups": ordered
        logistic regression (R MASS::polr()); give the order of text groups, lowest first, with in_order=["low",
        "middle", "high"]. outcome="groups": multinomial logistic regression, each group against the first (R
        nnet::multinom()). outcome="shares": beta regression for shares between 0 and 1 (R betareg). outcome="counts
        with many zeros": zero-inflated Poisson regression (R pscl::zeroinfl()); "counts with many zeros that vary a
        lot": zero-inflated negative binomial (pscl::zeroinfl(dist = "negbin")). outcome="counts in two steps" (a
        hurdle model; "hurdle" works too): first zero or not, then how many among the counts above 0 (R
        pscl::hurdle()); "counts in two steps that vary a lot" with a negative binomial second step.
        zero_part_using=["distance"] gives the zero part its own columns (R pscl's y ~ x | z).

        More to ask of the same model: show="risk ratios" with outcome="yes or no": risk ratios instead of odds
        ratios, by modified Poisson regression (Zou 2004; R glm(family = poisson) with sandwich::vcovHC(type =
        "HC0")); test_method="log-binomial" fits a log-binomial model instead (R glm(family = binomial(link =
        "log")), which may not converge). show="standardised effects" (also "standardized effects"): each effect per
        standard deviation, from the model fitted again on z-scores (R effectsize::standardize_parameters(method =
        "refit")). show="how well it fits" gives back the fit measures instead, one row each with "measure" and
        "value": R squared, adjusted R squared, the model as a whole with its test, AIC, BIC and the rows used (or
        the deviance and a pseudo R squared, the variances of a mixed model ...), as R broom::glance() and
        statsmodels res.rsquared, res.aic; the effects table itself has one row per term:
          table = sdata.get_example("school")
          table.explain("marks", using=["hours", "breakfast"], show="how well it fits")
        table_of_tests="type 2" adds a table with one test for each column (an ANOVA table): "type 2" (the usual
        choice, R car::Anova(type = 2)), "type 3" (sum-to-zero coding, R car::Anova(type = 3)) or "in order" (R
        anova(); the order of using= matters), with partial eta-squared for numbers (R effectsize).

        Rows that belong together: grouped_by="school": a mixed model with its own starting level for each school (R
        lme4::lmer()), for rows that belong together; grouped_by=["school", "class"] for classes inside schools ((1
        | school/class)). own_slope_for="hours" gives each school its own slope for hours too (R lme4::lmer()
        itself, (1 + hours | school)). matched_by="set" with outcome="yes or no": conditional logistic regression
        for matched case-control sets (R survival::clogit(); statsmodels ConditionalLogit).

        Curves, odd values, empty cells and time: curve_for="hours" lets "hours" follow a curve instead of a
        straight line (a generalised additive model with a smooth term s(hours), R mgcv::gam(marks ~ s(hours) +
        ..., method = "REML")). giving_outliers_less_weight=True: robust regression (Huber's M-estimation, R
        MASS::rlm(); statsmodels RLM), so a few outliers in the column explained pull the effects less. Not the same
        as robust_errors=True, which keeps the effects and only changes their standard errors. empty_cells="multiple
        imputation" fills in empty cells 20 times (R mice()) instead of leaving those rows out; with_seed= fixes the
        random filling. for_percentile=90 (outcome="numbers") fits the line under which 90 % of the values fall
        instead of the average line (quantile regression, R quantreg::rq(tau = 0.9), needs R); a list such as [10,
        50, 90] gives one block per percentile. changes_at={"month": 37} adds a jump in level and a change of slope
        at month 37 (an interrupted time series), with the lag-1 autocorrelation of the leftovers.

        Under a survey design (table.use_survey_design) it fits a survey-weighted model, R survey::svyglm (outcome=
        "numbers", "yes or no" or "counts").

        For experts: outcome="counts (overdispersed)": quasi-Poisson (R glm(family = quasipoisson)); link=
        (experts): "probit" or "cloglog" for yes or no, "identity" or "sqrt" for counts, "inverse" or "identity" for
        positive numbers; the effects are then on that scale, not ratios. weights="precision": each row counts as
        much as its weight says (precision weights, R lm(weights =) and glm(weights =); statsmodels WLS and
        GLM(var_weights=)); rows with weight 0 are left out, as R does. The field term of the robust
        estimator: giving_outliers_less_weight="M" is the same as True; "S" the S-estimator (statsmodels RLMDetS)
        and "MM" the MM-estimator (statsmodels RLMDetSMM, as R robustbase::lmrob()), which also resist unusual
        values in the using= columns, up to half of the rows. curve_for="hours" with with_knots=3: "hours" follows a
        natural cubic spline whose pieces join at 3 knots, the points where the pieces of the curve join (R
        splines::ns(hours, df = 4); patsy cr()); the printout gives the test of the whole curve, which asks whether
        "hours" matters at all (is the curve flat?), not whether it bends. repeats_every=12 with curve_for="month"
        makes the curve cyclic, its end joined to its start (hour of day, month of year): R mgcv's cyclic cubic
        spline s(month, bs = "cc") with its ends one cycle apart, starting half the smallest gap between the values
        before the first value (knots = list(month = c(0.5, 12.5)) for months 1 to 12); the printout says the ends.
        interval_by="profile" (or "profile likelihood"): profile-likelihood 95 % intervals for yes or no and counts
        (R confint() of the glm; needs R); interval_by="bootstrap": BCa intervals from resamples=9999 resamples of
        the rows (with_seed=1; SciPy bootstrap, as R boot::boot.ci()). A group with only a few rows can be missing
        from a resample; explain() then stops, and whether that happens depends on with_seed=. Fewer resamples are
        not the fix: merge the rare group, or use interval_by="profile" (yes or no and counts).
        p_value_by="likelihood ratio": a likelihood-ratio test for each column (R drop1(m, test = "LRT")) instead of
        the Wald z-test.

        test_whether="hours = sleep" tests an equation of the effects after the model: are the effects of hours and
        sleep the same size? (a test of a linear hypothesis, statsmodels f_test() for numbers, an F test, and
        wald_test(scalar=True) for yes or no, counts and positive numbers, a Wald chi-square test, as R
        car::linearHypothesis()). Write the equations in the names of the "term" column of the result: "hours = 2",
        "hours = 2 * sleep", "hours + sleep = 0", "class (green) = class (red)", "(intercept) = 30"; a list,
        test_whether=["hours = 0", "sleep = 0"], tests them together (one joint test). A number always means the
        number; write spaces around + and - (a column named "x-1" is read as that column), and "hours" alone means
        "hours = 0". With robust_errors="school" the F test takes the number of schools - 1 as its second degrees of
        freedom, as statsmodels does (R linearHypothesis() takes the rows less the effects). For yes or no and
        counts the equations are about the effects on the model's own scale (log odds, log rates), so "hours = 0"
        means an odds or rate ratio of 1. With robust_errors= the test uses the robust errors (R
        linearHypothesis(vcov. =)); it works with weights= too. Compare effects measured in the same unit (hours
        against hours, not hours against kilograms), or test the standardised effects with show="standardised
        effects". The test is printed after the model and added to the result as one row, "hours = sleep (test)",
        with its statistic, degrees of freedom 1 and 2 and p-value:
          table = sdata.get_example("school")
          table.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep")

        crossed_with="item" with grouped_by="subject": a second grouping crossed with the first, (1 | subject) + (1
        | item) (R lme4 itself), when each subject meets several items. p_value_by="satterthwaite" (or "few groups")
        gives t-tests with Satterthwaite degrees of freedom (R lmerTest) instead of Wald z-tests;
        p_value_by="kenward-roger" (or "few groups, adjusted errors") t-tests with Kenward-Roger degrees of freedom
        and adjusted standard errors (R lmerTest with pbkrtest; slow above about 3000 rows, which a note says).
        effects="for the whole population" fits GEE instead (statsmodels, as R geepack::geeglm()): effects averaged
        over all groups, with within_groups="alike" (the default), "in time order" (rows in table order, R geepack)
        or "independent"; GEE takes time=, out_of= (R geepack) and link= for yes or no too. within_groups="each pair
        its own" gives each pair of positions in a group its own correlation (statsmodels Unstructured;
        "unstructured" works too), "by gap in time" one correlation for each gap between rows up to rows_back= rows
        (1 unless given; statsmodels Stationary; "stationary" works too); the rows of each group are taken in table
        order. grouped_by=["school", "class"] with effects="for the whole population" is GEE with classes inside
        schools (statsmodels Nested). outcome="ordered groups" with grouped_by= and effects="for the whole
        population" is ordinal GEE (statsmodels OrdinalGEE): within_groups="alike" one odds ratio for every pair of
        rows in a group (GlobalOddsRatio), "independent" OrdinalIndependence. interval=90 sets the level of the Wald
        intervals of the ordered groups, with or without GEE (statsmodels OrderedModel and GEEResults
        conf_int(alpha=)); the cut-points stay log-odds.

        robust_errors=True (experts) gives robust standard errors (sandwich, HC3, as R sandwich::vcovHC()), which
        stay right when the spread is not the same everywhere; it does not make the model resistant to outliers
        (giving_outliers_less_weight=True does). robust_errors="school" (a column) gives errors that allow rows of
        the same school to be alike (cluster-robust: statsmodels cov_type="cluster" with groups= the school, R
        sandwich::vcovCL(m, cluster = ~school)); robust_errors="HC0", "HC1", "HC2" or "HC3" chooses the sandwich
        kind (statsmodels cov_type=). robust_errors="in time order" (outcome="numbers") gives errors that allow rows
        near each other in table order to be alike (Newey-West, statsmodels cov_type="HAC", as R
        sandwich::NeweyWest(m, lag = , prewhite = FALSE, adjust = FALSE)); rows_back=4 sets how many rows back they
        may be alike, and without it Newey and West's rule floor(4 (n / 100) ^ (2 / 9)) is used and printed. Sort
        the table first (table.sort_by("week")) when its rows are not in time order. A list combines two:
        robust_errors=["firm", "year"] allows rows of the same firm and rows of the same year to be alike (two-way
        clusters, statsmodels cov_type="cluster" with both columns, as R sandwich::vcovCL(m, cluster = ~firm +
        year)); robust_errors=["firm", "in time order"] allows rows of the same firm near each other in table order
        to be alike (Newey-West within each firm, statsmodels cov_type="hac-panel"); the rows of each firm must then
        come together in the table. With weights= every kind of robust_errors= is the sandwich of the weighted model
        (statsmodels WLS(weights=).fit(cov_type=) for least squares, R sandwich of glm(weights =) for the other
        outcomes). spread_changes_with="site" lets each site have its own spread (a number column: the spread grows
        as a power of it), and neighbours_alike_in_order_of="date" lets rows next to each other in date order be
        alike (AR(1)): generalised least squares, R nlme::gls() (needs R).

        through="job_seeking" with using="treatment" (one column with two values) splits the effect of treatment
        into the part that goes through job_seeking (the indirect effect) and the rest (the direct effect): causal
        mediation analysis (statsmodels Mediation, as R mediation::mediate()), with allowing_for= the columns to
        take into account in both models and against= the starting value of using=. The printout says what the
        answer rests on.

        test_method="bayesian" fits the model the Bayesian way: R rstanarm::stan_glm() (outcome="numbers", "yes or
        no" or "counts"), or stan_glmer() with grouped_by="school", with 4 chains of 2000 iterations and seed =
        with_seed. It prints the prior used (rstanarm's default weakly informative priors, scaled to the data, from
        prior_summary()), each effect as the posterior median with its 95 % credible interval (odds or rate ratios
        for yes/no and counts), and R-hat and effective draws from the posterior package; it warns, with what to do,
        before any estimate when the chains do not agree (R-hat not below 1.01), when there are too few effective
        draws (below 400) or divergent transitions. check_model_of(..., test_method="bayesian") draws the posterior
        predictive check. Needs R (rstanarm, a large optional package).

        A list of columns, table.explain(["marks", "hours"], using=["sleep", "class"]), explains them together (a
        multivariate linear model, statsmodels MultivariateLS): one row for each column and term, with "column"
        first, then one row for each term with Pillai's trace from its mv_test(), which tests the term on all the
        columns at once (as R car::Manova() when there is no interaction). It takes using= and no other option.

        split_gap_between="sex" splits the gap between the averages of two groups into the explained part (the
        groups differ in the using= columns) and the part not explained (the same values bring a different average):
        the two-fold Oaxaca-Blinder decomposition, statsmodels OaxacaBlinder(...).two_fold() (the pooled model; the
        group with the higher average first). It gives back the rows "gap", "explained part" and "part not
        explained", and takes using= and no other option:
          table.explain("marks", using=["hours", "sleep"], split_gap_between="breakfast")

        sorted_by="time" with rows_back=2 explains a column from its own last 2 rows and the using= columns now and
        in their last 2 rows, the rows taken in time order (an autoregressive distributed lag model, statsmodels
        ARDL, a constant and least squares); rows_back="automatic" lets statsmodels ardl_select_order choose the
        rows back by AIC. show="long run" gives the error-correction form instead (statsmodels UECM): the long-run
        relation and the bounds test of whether there is a long-run link. It takes using= and no other option:
          table = sdata.get_example("sensor")
          table.explain("signal", using=["vibration"], sorted_by="time", rows_back=2)

        GLM families and count models (statsmodels): outcome="positive numbers or zero" is Tweedie regression for
        amounts that are often exactly 0, otherwise positive (catch, biomass, claims; statsmodels GLM Tweedie, as R
        glm(family = statmod::tweedie(var.power = 1.5, link.power = 0))), spread_power=1.5 by default (between 1 and
        2), link= a number for a power link (link=1/3). outcome="positive numbers with a long tail": inverse
        Gaussian regression (a longer tail than Gamma's "positive numbers"; statsmodels InverseGaussian, R
        glm(family = inverse.gaussian(link = "log"))), link="inverse squared", "inverse" or "identity".
        outcome="counts with any spread": generalised Poisson (statsmodels GeneralizedPoisson), for counts that vary
        less, or more, than Poisson allows. outcome="counts that vary a lot" with spread_power=1 is NB1 (statsmodels
        NegativeBinomialP(p=1); spread_power=2 is the default). outcome="counts above zero" and "counts above zero
        that vary a lot": zero-truncated Poisson and negative binomial (statsmodels TruncatedLFPoisson,
        TruncatedLFNegativeBinomialP), for counts that cannot be 0. outcome="counts with many zeros and any spread":
        zero-inflated generalised Poisson (statsmodels ZeroInflatedGeneralizedPoisson), with zero_part_using=. These
        take using=, time= (the counts) and the options named; each says which it takes. interval=90 sets the level
        of their intervals (statsmodels conf_int(alpha=)); robust_errors=True gives statsmodels' sandwich for these
        models, cov_type="HC0", and robust_errors="school" errors that allow rows of the same school to be alike
        (cov_type="cluster"):
          table = sdata.get_example("school")
          table.explain("days_absent", using=["hours"], outcome="counts with any spread")
        link= (experts) also takes "cauchit", "log-log" and "log of one minus" for yes or no (statsmodels links
        Cauchy, LogLog, LogC) and "negative binomial" for counts that vary a lot; with these, robust_errors=True is
        statsmodels GLM's sandwich cov_type="HC0" and a column cov_type="cluster". matched_by="set" also works with
        outcome="counts" (conditional Poisson, statsmodels ConditionalPoisson) and outcome="groups" (conditional
        multinomial logit, statsmodels ConditionalMNLogit).
        """
        if repeats_every is not None and (curve_for is None or with_knots is not None):
            raise SimplydataError('repeats_every= makes the curve of curve_for= join its end to its start (a cyclic '
                                  'curve); give it with curve_for= and without with_knots=, for example '
                                  'table.explain("deaths", using=["month"], curve_for="month", repeats_every=12).')
        if sorted_by is not None:  # statsmodels batch 3 (approved by Manish 2026-12-03, 3.6): ARDL and UECM
            import inspect

            options = dict(locals())
            given = [f"{name}=" for name, p in inspect.signature(ModelWords.explain).parameters.items()
                     if name not in ("self", "column", "using", "sorted_by", "rows_back", "show")
                     and options[name] is not p.default and options[name] != p.default]
            if given:
                raise SimplydataError("sorted_by= with rows_back= explains a column from the past of itself and of the "
                                      f"using= columns (statsmodels ARDL); leave out {', '.join(given)}.\n"
                                      f"For example, {_call_example(column, using, sorted_by=sorted_by, rows_back=rows_back)}")
            if rows_back is None:
                raise SimplydataError("sorted_by= puts the rows in time order for rows_back=, the rows back of each "
                                      'column; give both, for example table.explain("signal", using=["vibration"], '
                                      'sorted_by="time", rows_back=2).')
            from .checking_more import explain_over_time

            return explain_over_time(self, column, using, sorted_by, rows_back, show)
        if isinstance(column, (list, tuple)) or split_gap_between is not None:
            # statsmodels batch 1 (approved by Manish 2026-12-03): 1.13 a list explained together, 1.2 the gap split
            import inspect

            options = dict(locals())
            alone = ("self", "column", "using", "split_gap_between") + (("interval",) if split_gap_between is None
                                                                         else ())
            given = [f"{name}=" for name, p in inspect.signature(ModelWords.explain).parameters.items()
                     if name not in alone and options[name] is not p.default and options[name] != p.default]
            what = ("split_gap_between= splits the gap between two groups (statsmodels OaxacaBlinder)"
                    if split_gap_between is not None else
                    "A list of columns to explain fits a multivariate linear model (statsmodels MultivariateLS)")
            if given and split_gap_between is None and "robust_errors=" in given:
                raise SimplydataError(f"{what} from using= and interval=: statsmodels MultivariateLS has no robust "
                                      "(sandwich) errors (its fit() takes no cov_type=), so leave out "
                                      f"{', '.join(given)}.\nFor example, " + _call_example(column, using))
            if given and split_gap_between is None:
                raise SimplydataError(f"{what} from using= and interval= alone; leave out {', '.join(given)}.\n"
                                      "For example, " + _call_example(column, using))
            if "interval=" in given:
                # coordinator's step 0 (b), 2026-12-03: the parent has no interval at a level, so the refusal stays
                raise SimplydataError(
                    f"{what} with no interval: the parent, statsmodels OaxacaBlinder.two_fold(std=True), gives only "
                    "bootstrap standard errors (the spread of the resampled parts after trimming their outer ends, its "
                    "conf=0.99), not an interval at a level you choose, so leave out "
                    f"{', '.join(given)}.\nFor example, "
                    + _call_example(column, using, split_gap_between=split_gap_between))
            if given:
                raise SimplydataError(f"{what} from using= alone; leave out {', '.join(given)}.\nFor example, "
                                      + _call_example(column, using, split_gap_between=split_gap_between))
            if split_gap_between is not None:
                if isinstance(column, (list, tuple)):
                    raise SimplydataError("split_gap_between= splits the gap in the average of one column; give one "
                                          "column to explain.")
                from .checking_more import explain_gap

                return explain_gap(self, column, using, split_gap_between)
            from .checking_more import explain_together

            from .stat_tests import _interval_level

            level = _interval_level("explain", interval, 'table.explain(["marks", "hours"], using=["sleep"], interval=90)')
            return explain_together(self, list(column), using, level)
        from .models_families import FAMILY_OPTIONS, route

        family = route(OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome) if isinstance(outcome, str) else outcome,
                       spread_power)
        if family is not None:  # statsmodels batch 4 (approved by Manish 2026-12-03): GLM families and count models
            import inspect

            options = dict(locals())
            allowed = ("self", "column", "using", "outcome") + FAMILY_OPTIONS[family]
            given = [f"{name}=" for name, p in inspect.signature(ModelWords.explain).parameters.items()
                     if name not in allowed and options[name] is not p.default and options[name] != p.default]
            if given:
                takes = _list_words(["using="] + [f"{name}=" for name in FAMILY_OPTIONS[family]])
                raise SimplydataError(f'outcome="{family}"{" with spread_power=" if family == "counts that vary a lot" else ""} '
                                      f"takes {takes}; leave out {', '.join(given)}.\nFor example, "
                                      + _call_example(column, using, outcome=outcome, spread_power=spread_power))
            return self._explain_family(family, column, using, link, spread_power, time, zero_part_using, interval,
                                        robust_errors)
        from .models_extra import asks_for_fit_table
        if test_whether is not None:  # book gaps, batch E2 (O21): tests of linear hypotheses, lm and GLM only
            from . import effect_tests
            from .models_extra import SHOW_SPELLINGS

            test_whether = effect_tests.read_equations(test_whether)
            shown = SHOW_SPELLINGS.get(show.strip().lower(), show.strip().lower()) if isinstance(show, str) else show
            effect_tests.check_options([
                ("grouped_by=", grouped_by, None), ("crossed_with=", crossed_with, None),
                ("own_slope_for=", own_slope_for, None), ("effects=", effects, "for the average group"),
                ("curve_for=", curve_for, None), ("test_method=", test_method, None),
                ("empty_cells=", empty_cells, "leave out"), ("matched_by=", matched_by, None),
                ("through=", through, None), ("allowing_for=", allowing_for, None), ("against=", against, None),
                ("spread_changes_with=", spread_changes_with, None),
                ("neighbours_alike_in_order_of=", neighbours_alike_in_order_of, None),
                ("changes_at=", changes_at, None), ("for_percentile=", for_percentile, None),
                ("giving_outliers_less_weight=", giving_outliers_less_weight, False),
                ("zero_part_using=", zero_part_using, None),
                ("show=", show if shown in ("risk ratios", "changes in chance") or asks_for_fit_table(show) else None,
                 None)])
            effect_tests.check_outcome(OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
                                       if isinstance(outcome, str) else outcome)
        if asks_for_fit_table(show):  # the same model and printout; the fit measures come back as the table
            given = {k: v for k, v in locals().items()
                     if k not in ("self", "show", "asks_for_fit_table", "FAMILY_OPTIONS", "route", "family")}
            return self._fit_measures_table(self.explain(**given))
        from .stat_tests import _interval_level, _no_interval, _no_sides, _side_given

        level = _interval_level("explain", interval, 'table.explain("marks", using=["hours", "breakfast"], interval=90)')
        _no_sides(_side_given(sides, higher, lower, None),
                  "explain() fits a model (statsmodels, as R lm() and glm()) whose tests of each effect look either "
                  "way; for one column at a time, compare_averages_of(..., sides=1, higher=) or "
                  'find_correlation_between(..., sides=1, higher="positive") ask a one-sided question')
        if self._survey_on():
            self._survey_only("explain", locals(), ("column", "using", "outcome"))
            return self._survey_explain(column, using, outcome)
        step = "explain"
        if self._check_bayesian(step, test_method):
            from . import bayes_words

            bayes_words.check_bayes_options(step, [
                ("empty_cells=", empty_cells, "leave out"), ("time=", time, None), ("out_of=", out_of, None),
                ("in_order=", in_order, None), ("link=", link, None), ("table_of_tests=", table_of_tests, None),
                ("own_slope_for=", own_slope_for, None), ("robust_errors=", robust_errors, False),
                ("p_value_by=", p_value_by, "wald"), ("effects=", effects, "for the average group"),
                ("within_groups=", within_groups, "alike"), ("curve_for=", curve_for, None),
                ("weights=", weights, None), ("show=", show, None),
                ("matched_by=", matched_by, None), ("giving_outliers_less_weight=", giving_outliers_less_weight, False),
                ("with_knots=", with_knots, None), ("interval_by=", interval_by, "wald"), ("resamples=", resamples, None),
                ("crossed_with=", crossed_with, None), ("zero_part_using=", zero_part_using, None),
                ("for_percentile=", for_percentile, None), ("changes_at=", changes_at, None),
                ("spread_changes_with=", spread_changes_with, None),
                ("neighbours_alike_in_order_of=", neighbours_alike_in_order_of, None), ("through=", through, None),
                ("allowing_for=", allowing_for, None), ("against=", against, None), ("interval=", interval, 95)],
                light=False)
            if isinstance(outcome, str):
                outcome = OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
            return bayes_words.explain(self, column, using, outcome, grouped_by, bayes_words.check_seed(with_seed))
        # S3d-2 (epidemiology and cause and effect): mediation (table/mediation.py)
        if through is not None or allowing_for is not None or against is not None:
            if through is None:
                raise SimplydataError("allowing_for= and against= on explain() go with through= (a mediation "
                                      "analysis). Without it, put the columns to take into account in using=.\n"
                                      'For example, table.explain("marks", using=["hours", "breakfast"])')
            from .mediation import explain_through

            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("through= (the mediation analysis, R mediation::mediate())"))
            if isinstance(outcome, str):
                outcome = OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
            if isinstance(with_seed, bool) or not isinstance(with_seed, int):
                raise SimplydataError("with_seed= is a whole number that fixes the random simulation, for example "
                                      "with_seed=1.")
            rows = explain_through(self, column, using, through, allowing_for, outcome, with_seed, against, [
                ("grouped_by=", grouped_by, None), ("empty_cells=", empty_cells, "leave out"), ("time=", time, None),
                ("out_of=", out_of, None), ("in_order=", in_order, None), ("link=", link, None),
                ("table_of_tests=", table_of_tests, None), ("own_slope_for=", own_slope_for, None),
                ("robust_errors=", robust_errors, False), ("p_value_by=", p_value_by, "wald"),
                ("effects=", effects, "for the average group"), ("within_groups=", within_groups, "alike"),
                ("curve_for=", curve_for, None), ("weights=", weights, None), ("show=", show, None),
                ("test_method=", test_method, None), ("matched_by=", matched_by, None),
                ("giving_outliers_less_weight=", giving_outliers_less_weight, False), ("with_knots=", with_knots, None),
                ("interval_by=", interval_by, "wald"), ("resamples=", resamples, None),
                ("crossed_with=", crossed_with, None), ("zero_part_using=", zero_part_using, None),
                ("for_percentile=", for_percentile, None), ("changes_at=", changes_at, None),
                ("spread_changes_with=", spread_changes_with, None),
                ("neighbours_alike_in_order_of=", neighbours_alike_in_order_of, None)])
            from .risk_words import _rows_table

            backend = self._frame.implementation
            return _rows_table(lambda d: self._new_table(nw.from_dict(d, backend=backend)), rows)
        # S3a-3 (checking and comparing): generalised least squares (table/checking_more.py)
        if spread_changes_with is not None or neighbours_alike_in_order_of is not None:
            from .checking_more import explain_gls

            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("generalised least squares (R nlme::gls())"))
            return explain_gls(self, column, using, spread_changes_with, neighbours_alike_in_order_of, [
                ("outcome=", outcome, "numbers"), ("grouped_by=", grouped_by, None),
                ("empty_cells=", empty_cells, "leave out"), ("time=", time, None), ("out_of=", out_of, None),
                ("in_order=", in_order, None), ("link=", link, None), ("table_of_tests=", table_of_tests, None),
                ("own_slope_for=", own_slope_for, None), ("robust_errors=", robust_errors, False),
                ("p_value_by=", p_value_by, "wald"), ("effects=", effects, "for the average group"),
                ("within_groups=", within_groups, "alike"), ("curve_for=", curve_for, None),
                ("weights=", weights, None), ("show=", show, None), ("test_method=", test_method, None),
                ("matched_by=", matched_by, None), ("giving_outliers_less_weight=", giving_outliers_less_weight, False),
                ("with_knots=", with_knots, None), ("interval_by=", interval_by, "wald"), ("resamples=", resamples, None),
                ("crossed_with=", crossed_with, None), ("zero_part_using=", zero_part_using, None),
                ("for_percentile=", for_percentile, None), ("changes_at=", changes_at, None)])
        # S3a-2 (lines and curves): percentile lines and a change at a known point (table/lines_more.py)
        if changes_at is not None:
            from .lines_more import explain_changes

            if for_percentile is not None:
                raise SimplydataError("changes_at= and for_percentile= cannot be used together yet.")
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("changes_at= (a change at a known point)"))
            return explain_changes(self, column, using, changes_at, dict(
                outcome=outcome, grouped_by=grouped_by, empty_cells=empty_cells, with_seed=with_seed, time=time,
                out_of=out_of, in_order=in_order, link=link, table_of_tests=table_of_tests, own_slope_for=own_slope_for,
                robust_errors=robust_errors, p_value_by=p_value_by, effects=effects, within_groups=within_groups,
                curve_for=curve_for, weights=weights, show=show, test_method=test_method, matched_by=matched_by,
                giving_outliers_less_weight=giving_outliers_less_weight, with_knots=with_knots,
                interval_by=interval_by, resamples=resamples, crossed_with=crossed_with,
                zero_part_using=zero_part_using))
        if for_percentile is not None:
            from .lines_more import explain_percentile, read_percentiles

            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("for_percentile= (statsmodels QuantReg)"))
            return explain_percentile(self, column, using, outcome, read_percentiles(for_percentile), [
                ("grouped_by=", grouped_by, None), ("empty_cells=", empty_cells, "leave out"), ("time=", time, None),
                ("out_of=", out_of, None), ("link=", link, None), ("table_of_tests=", table_of_tests, None),
                ("own_slope_for=", own_slope_for, None), ("robust_errors=", robust_errors, False),
                ("p_value_by=", p_value_by, "wald"), ("curve_for=", curve_for, None), ("weights=", weights, None),
                ("show=", show, None), ("test_method=", test_method, None), ("matched_by=", matched_by, None),
                ("giving_outliers_less_weight=", giving_outliers_less_weight, False), ("with_knots=", with_knots, None),
                ("interval_by=", interval_by, "wald"), ("resamples=", resamples, None),
                ("crossed_with=", crossed_with, None), ("zero_part_using=", zero_part_using, None)])
        robust, smooth_for = robust_errors, curve_for
        # real-chains names (approved by Manish 2026-11-30, D1): robust_errors="school" (a column) gives errors that
        # allow rows of the same school to be alike (cluster-robust); "HC0" ... "HC3" are the sandwich kinds
        robust_how = self._robust_how(robust)
        robust = bool(robust)
        within_text = within_groups.strip().lower() if isinstance(within_groups, str) else within_groups
        by_gap = WITHIN_SPELLINGS.get(within_text, within_text) == "by gap in time"
        if rows_back is not None and robust_how[0] not in ("HAC", "hac-panel") and not by_gap:
            raise SimplydataError('rows_back= on explain() goes with robust_errors="in time order" (how many rows back '
                                  'the errors may be alike), for example table.explain("sales", using=["price"], '
                                  'robust_errors="in time order", rows_back=4), with sorted_by= (the past rows of '
                                  'each column, an ARDL model), for example table.explain("signal", '
                                  'using=["vibration"], sorted_by="time", rows_back=2), or with within_groups="by gap '
                                  'in time" (GEE: the longest gap between rows of a group that has its own '
                                  'correlation), for example table.explain("marks", using=["hours"], '
                                  'grouped_by="school", effects="for the whole population", within_groups="by gap in '
                                  'time", rows_back=2).')
        if rows_back is not None and by_gap and (isinstance(rows_back, bool) or not isinstance(rows_back, int)
                                                 or rows_back < 1):
            raise SimplydataError(f'rows_back= with within_groups="by gap in time" is the longest gap, in rows, that '
                                  f"has its own correlation: a whole number of 1 or more, not {rows_back!r} (with no gap "
                                  'at all, within_groups="independent").\nFor example, '
                                  + _call_example(column, using, grouped_by=grouped_by,
                                                  effects="for the whole population", within_groups="by gap in time",
                                                  rows_back=1))
        if rows_back is not None and (isinstance(rows_back, bool) or not isinstance(rows_back, int) or rows_back < 0):
            raise SimplydataError(f"rows_back= is a whole number of rows, 0 or more, such as rows_back=4; not "
                                  f"{rows_back!r}.")
        if isinstance(with_seed, bool) or not isinstance(with_seed, int):
            raise SimplydataError("with_seed= is a whole number that fixes the random filling-in or resampling, for "
                                  "example with_seed=1.")
        if isinstance(outcome, str):
            outcome = OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
        options = self._read_options(step, outcome, grouped_by, empty_cells, time, out_of, link, table_of_tests,
                                     own_slope_for, robust, p_value_by, effects, curve_for, weights, show, test_method,
                                     matched_by, giving_outliers_less_weight, with_knots, interval_by, resamples,
                                     crossed_with, zero_part_using, with_seed, column=column, using=using)
        if options["likelihood_ratio"]:
            p_value_by = "wald"
        grouped_by, inner = self._read_nested(step, grouped_by, own_slope_for, p_value_by, effects, robust, table_of_tests,
                                              column=column, using=using, outcome=outcome)
        terms, pieces, variables, raw, missing, kinds = self._model_parts(
            step, column, using, outcome, grouped_by, empty_cells, time=time, out_of=out_of,
            extra=options["columns"])
        if inner is not None:
            self._model_parts(step, column, using, outcome, inner, empty_cells)  # the same checks for the inner column
            raw[inner], missing[inner], kinds[inner] = self._inner_column(inner)
        names = [column] + variables + ([grouped_by] if grouped_by is not None else [])
        names += [v for v in (time, out_of, inner) if v is not None]
        names += [v for _, v in options["columns"] if v not in names]
        for group_column in ([robust_how[1]] if robust_how[0] == "cluster" else
                             list(robust_how[1]) if robust_how[0] in ("two-way", "hac-panel") else []):
            if group_column not in names:  # a row without its school is left out
                missing[group_column] = np.asarray(self._frame[group_column].is_null().to_numpy(), dtype=bool)
                names.append(group_column)
        self._check_link(step, outcome, link, grouped_by, empty_cells)
        grouping = self._check_grouping(step, outcome, grouped_by, own_slope_for, p_value_by, effects, within_groups,
                                        variables, kinds, column=column, in_order=in_order)
        if grouping.get("corr") == "stationary":  # statsmodels batch 7, 7.2: statsmodels Stationary(max_lag=1) unless
            grouping["rows_back"] = 1 if rows_back is None else rows_back  # rows_back= says the longest gap
        if inner is not None and grouping.get("effects") == EFFECTS[1]:  # statsmodels batch 7, 7.3: GEE, Nested
            if grouping["corr"] != "exchangeable":
                raise SimplydataError(
                    f'Groups inside groups (grouped_by=["{grouped_by}", "{inner}"]) with GEE take statsmodels\' Nested '
                    f'structure: rows of the same "{grouped_by}" alike, and rows of the same "{inner}" inside it more '
                    "alike. within_groups= has no other choice here; leave it out.\nFor example, "
                    + _call_example(column, using, outcome=None if outcome == "numbers" else outcome,
                                    grouped_by=[grouped_by, inner], effects="for the whole population"))
            grouping = dict(grouping, corr="nested")
        self._check_robust(robust, outcome, grouped_by, empty_cells, table_of_tests)
        if table_of_tests is not None and smooth_for is None:  # all of test_type='s checks before anything is printed
            from .anova_tables import read_test_type

            table_of_tests = read_test_type(table_of_tests)
            if grouped_by is not None:
                raise SimplydataError("table_of_tests= is not available with grouped_by= yet; the whole-column Wald tests "
                                      "are printed instead.")
            if outcome in MORE_OUTCOMES + EXPLAIN_ONLY or empty_cells != "leave out":
                raise SimplydataError(f'table_of_tests= cannot be used with outcome="{outcome}" or multiple imputation '
                                      "yet.")
            if time is not None or out_of is not None or link not in (None, LINKS.get(outcome, (None,))[0]):
                raise SimplydataError("table_of_tests= cannot be used with time=, out_of= or link= yet.")
        if matched_by is not None:
            keep = ~np.any([missing[nm] for nm in names], axis=0)
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("matched_by= (conditional logistic regression)"))
            _skipped_note(int((~keep).sum()), names)
            _lost_levels(variables, raw, kinds, keep)
            return self._explain_matched(step, column, matched_by, terms, pieces, variables, raw, kinds, keep,
                                         outcome)
        if smooth_for is not None and options["knots"] is None:
            keep = ~np.any([missing[nm] for nm in names], axis=0)
            smooth = self._check_smooth(smooth_for, outcome, terms, kinds, raw, grouped_by, empty_cells, robust,
                                        table_of_tests, time, out_of, link, in_order, keep)
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("curve_for= (R mgcv::gam())"))
            _skipped_note(int((~keep).sum()), names)
            _lost_levels(variables, raw, kinds, keep)
            model = self._fit_model(step, column, outcome, None, terms, variables, raw, kinds, keep)
            if repeats_every is not None:  # statsmodels batch 1 (owner decision 2026-12-03, 1.6): a cyclic curve
                model["cyclic"] = self._cyclic_ends(smooth, repeats_every, model)
            return self._explain_gam(model, pieces, smooth)
        if robust_how[0] in ("HAC", "two-way", "hac-panel") and outcome != "numbers":
            # statsmodels batch 2 (approved 2026-12-03, 2.8 and 2.9): statsmodels OLS or WLS cov_type=, least squares
            raise SimplydataError(f"robust_errors={robust_errors!r} works with outcome=\"numbers\" (statsmodels OLS) "
                                  "for now; robust_errors=True or a column works with the other outcomes.")
        if robust and link in BATCH4_LINKS:
            # coordinator's decision 2026-12-03: the batch 4 links take statsmodels GLM's own sandwiches, HC0 (True)
            # and cluster; asked for HC1, HC2 or HC3 statsmodels GLM gives the HC0 numbers, so those stop
            if robust_errors is True:
                robust_how = ("HC0", None)
            elif robust_how[0] in ("HC1", "HC2", "HC3"):
                raise SimplydataError(
                    f'robust_errors="{robust_errors}" with link="{link}": the parent, statsmodels GLM, has only the HC0 '
                    "sandwich for a GLM (asked for HC1, HC2 or HC3 it gives the HC0 numbers), so simplydata gives HC0.\n"
                    "For example, " + _call_example(column, using, outcome=outcome, link=link, robust_errors=True))
        if outcome in MORE_OUTCOMES:
            if outcome == "ordered groups" and in_order is None and kinds[column] != "number":
                # follow-ups 2026-12-03: the refusal ends with the whole call, the groups as found, to put in order
                from .models_more import _sort_key

                found = [_label(v) for v in sorted({v for v, m in zip(raw[column], missing[column]) if not m},
                                                   key=_sort_key)]
                raise SimplydataError(
                    f'outcome="ordered groups" needs the order of the groups in "{column}", lowest first, in '
                    "in_order=; below they are in sorted order, so put them in the right order.\nFor example, "
                    + _call_example(column, using, outcome="ordered groups", in_order=found,
                                    grouped_by=grouped_by,  # one column: OrdinalGEE has no groups inside groups
                                    effects=EFFECTS[1] if grouped_by is not None else None))
            if grouped_by is not None and outcome in ("ordered groups", "groups") and empty_cells == "leave out":
                # statsmodels batch 7 (approved by Manish 2026-12-03, 7.4): ordinal GEE
                self._check_ordinal_gee(column, using, outcome, grouped_by, inner, grouping, in_order)
                keep = ~np.any([missing[nm] for nm in names], axis=0)
                _skipped_note(int((~keep).sum()), names)
                _lost_levels(variables, raw, kinds, keep)
                model = self._more_model(step, column, outcome, terms, variables, raw, kinds, keep, in_order)
                model["groups"] = np.array(_labels_apart(grouped_by, raw[grouped_by][keep]), dtype=object)
                if len(set(model["groups"].tolist())) < 2:
                    raise SimplydataError(f'grouped_by="{grouped_by}" needs at least 2 groups.')
                # interval= (owner's follow-ups 2026-12-03): statsmodels GEEResults.conf_int(alpha=), Wald at that level
                model.update(gee=grouping["corr"], grouped_by=grouped_by, level=level)
                from .models_more import explain_more

                return explain_more(self, step, column, outcome, pieces, model)
            if grouped_by is not None or empty_cells != "leave out":
                raise SimplydataError(f'outcome="{outcome}" cannot be used with grouped_by= or multiple imputation '
                                      "yet.")
            if outcome != "ordered groups":  # ordered groups: statsmodels OrderedModel conf_int(alpha=) (follow-ups)
                _no_interval(level, _EXPLAIN_LEVEL_FIXED.format(f'outcome="{outcome}"'))
            keep = ~np.any([missing[nm] for nm in names], axis=0)
            _skipped_note(int((~keep).sum()), names)
            _lost_levels(variables, raw, kinds, keep)
            return self._explain_more(step, column, outcome, terms, pieces, variables, raw, kinds, keep, in_order,
                                      options, level)
        if in_order is not None:
            raise SimplydataError('in_order= gives the order of the groups for outcome="ordered groups".')
        if empty_cells == "multiple imputation":
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format("multiple imputation (R mice pool())"))
            return self._explain_imputed(step, column, outcome, terms, pieces, variables, raw, missing, kinds, with_seed)
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        _skipped_note(int((~keep).sum()), names)
        _lost_levels(variables, raw, kinds, keep)
        splines = None
        if options["knots"] is not None:
            smooth = self._check_smooth(smooth_for, outcome, terms, kinds, raw, None, "leave out", False,
                                        None, None, None, None, in_order, keep, knots=True)
            splines = {name: options["knots"] for name in smooth}
        w, zero, knot_values = None, 0, None
        if weights is not None:
            from .models_extra import read_weights

            before = keep
            w, keep, zero = read_weights(weights, raw, kinds, keep)
            if splines:  # R's ns() places the knots on every row of the model frame, weight 0 or not
                knot_values = {name: raw[name][before].astype(float) for name in splines}
        if options["show"] == "standardised effects":
            from .models_extra import standardise

            numbers = [v for v in variables if kinds[v] == "number"]
            raw, spread = standardise(raw, keep, numbers + ([column] if outcome == "numbers" else []))
        if inner is not None:
            grouping = dict(grouping, inner=inner) if grouping.get("corr") == "nested" else {"inner": inner}
        if crossed_with is not None:
            grouping = dict(grouping or {}, crossed=crossed_with)
            grouping.setdefault("effects", EFFECTS[0])
            grouping.setdefault("slopes", [own_slope_for] if isinstance(own_slope_for, str) else
                                list(own_slope_for or []))
        model = self._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep, time=time,
                                out_of=out_of, link=None if link in (None, LINKS.get(outcome, (None,))[0]) else link,
                                grouping=dict(grouping or {}, knot_values=knot_values) if knot_values else grouping,
                                weights=w, splines=splines, kind=options["kind"])
        model["options"] = dict(options, weights_name=weights, zero_weights=zero, seed=with_seed, test_type=table_of_tests)
        if zero and robust_how[0] in ("HAC", "hac-panel"):
            raise SimplydataError(f'robust_errors={robust_errors!r} takes the rows in table order, and the {zero} rows '
                                  "with weight 0 would be left out of that order (R keeps them, with no weight). "
                                  "Remove those rows first, for example with table.remove_rows_where(...).")
        if options["show"] == "standardised effects":
            model["standardised"] = spread
        if options["show"] == "risk ratios":
            model["thing"] = "the chance of yes"
        if "satt" in model["fit"]:
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format(f"the {model['fit']['ddf']} tests of a mixed model (R "
                                                            "lmerTest)"))
        model["level"] = level
        if options["show"] == "changes in chance":
            _no_interval(level, _EXPLAIN_LEVEL_FIXED.format('show="changes in chance" (R marginaleffects)'))
            return self._changes_in_chance(model)
        if robust:
            groups = None
            if robust_how[0] == "cluster":
                groups = np.asarray(self._frame[robust_how[1]].to_list(), dtype=object)[keep]
            elif robust_how[0] in ("two-way", "hac-panel"):
                groups = np.column_stack([np.asarray(self._frame[c].to_list(), dtype=object)[keep]
                                          for c in robust_how[1]])
            self._make_robust(model, robust_how, groups, rows_back)
            if robust_how[0] in ("HAC", "hac-panel"):
                within = (None if robust_how[0] == "HAC" else
                          np.asarray(self._frame[robust_how[1][0]].to_list(), dtype=object))
                model["fit"]["robust_gaps"] = _rows_between(keep, within)
        self._after_fit(model, options, with_seed)
        if table_of_tests is not None:
            from .anova_tables import need_r_for

            need_r_for(model)  # R car::Anova() for yes/no and counts: missing R is said before the printout
        tested = None
        if test_whether is not None:  # book gaps, batch E2 (O21): run before the printout, so a stop prints nothing
            from . import effect_tests

            tested = effect_tests.run_test(model, test_whether)
        coef, tests = self._report(model, pieces, grouped_by)
        more = []
        if table_of_tests is not None:
            from .anova_tables import report

            more = report(model, table_of_tests)
        if tested is not None:
            from . import effect_tests

            more = list(more) + [effect_tests.report(model, tested)]
        result = self._term_table(model, coef, tests, more_rows=more)
        # new.add_predicted_column("marks", using=result) predicts from this model (missing-pieces names, item 9)
        object.__setattr__(result, "_explained", model)
        return result

    # ------------------------------------------------------------------ the S3a options
    def _read_options(self, step, outcome, grouped_by, empty_cells, time, out_of, link, test_type, own_slope_for,
                      robust, p_value_by, effects, curve_for, weights, show, method, matched_by, less_weight,
                      with_knots, interval_by, resamples, crossed_with, zero_part_using, seed, column=None, using=None):
        """Check the options added in S3a and how they combine, before anything is fitted or printed. Gives back
        a dict: the kind of model to fit (None: the outcome's own), the extra columns to read, and the choices."""
        from .models_extra import (INTERVAL_BY, INTERVAL_SPELLINGS, LR_SPELLINGS, METHOD_SPELLINGS, METHODS, SHOW,
                                   SHOW_SPELLINGS, check_knots, read_choice)

        show = read_choice("show", show, SHOW, SHOW_SPELLINGS,
                           'table.explain("passed", using=["hours", "breakfast"], outcome="yes or no", '
                           'show="risk ratios")')
        method = read_choice("test_method", method, METHODS, METHOD_SPELLINGS,
                             'table.explain("passed", using=["hours"], outcome="yes or no", show="risk ratios", '
                             'test_method="log-binomial")')
        interval = read_choice("interval_by", interval_by, INTERVAL_BY, INTERVAL_SPELLINGS,
                               'table.explain("passed", using=["hours"], outcome="yes or no", interval_by="profile")')
        likelihood_ratio = isinstance(p_value_by, str) and p_value_by.strip().lower() in LR_SPELLINGS
        knots = check_knots(with_knots, curve_for)
        less_weight = read_less_weight(less_weight)
        multiple = empty_cells != "leave out"
        nested = isinstance(grouped_by, (list, tuple)) and len(grouped_by) > 1
        basic = ("numbers", "yes or no", "counts", "counts (overdispersed)", "counts that vary a lot",
                 "positive numbers")
        kind = None
        columns = []
        for option, value in (("weights=", weights), ("matched_by=", matched_by), ("crossed_with=", crossed_with)):
            if value is not None:
                if not isinstance(value, str) or not value.strip():
                    raise SimplydataError(f"{option} names one column, in quotes.")
                columns.append((option, value))
        if zero_part_using is not None:
            zero_terms, _ = _read_using(step, zero_part_using, self._columns)
            columns += [("zero_part_using=", name) for name in dict.fromkeys(n for term in zero_terms for n in term)]

        def refuse(text):
            raise SimplydataError(text)

        # ---- show= and method=
        if show == "odds ratios" and not outcome.startswith("yes or no"):
            refuse('show="odds ratios" is the usual result for outcome="yes or no".')
        if method is not None and show != "risk ratios":
            refuse('test_method= says how risk ratios are found: test_method="log-binomial" goes with show="risk ratios", for '
                   'example table.explain("passed", using=["hours"], outcome="yes or no", show="risk ratios", '
                   'test_method="log-binomial").')
        if show == "risk ratios":
            if outcome != "yes or no":
                refuse('show="risk ratios" is for outcome="yes or no": the risk ratio compares chances of yes.')
            if grouped_by is not None or out_of is not None or link is not None or multiple or curve_for is not None \
                    or test_type is not None or robust or weights is not None or interval != "wald" or \
                    likelihood_ratio or less_weight:
                refuse('show="risk ratios" works on its own for now: leave out grouped_by=, out_of=, link=, '
                       "multiple imputation, curve_for=, table_of_tests=, robust_errors= (modified Poisson regression "
                       "already uses robust standard errors), weights=, interval_by= and p_value_by=.")
            kind = "riskratio" if method in (None, "modified poisson") else "logbinomial"
        if show == "changes in chance":  # real-chains names (approved by Manish 2026-11-30, D2)
            if outcome != "yes or no":
                refuse('show="changes in chance" is for outcome="yes or no": how much the chance of yes changes for '
                       'one more of each column, for example table.explain("passed", using=["hours"], outcome="yes or '
                       'no", show="changes in chance").')
            if grouped_by is not None or out_of is not None or link is not None or multiple or curve_for is not None \
                    or test_type is not None or robust or weights is not None or interval != "wald" or \
                    likelihood_ratio or less_weight:
                refuse('show="changes in chance" works on its own for now: leave out grouped_by=, out_of=, link=, '
                       "multiple imputation, curve_for=, table_of_tests=, robust_errors=, weights=, interval_by= and "
                       "p_value_by=.")
        if show == "standardised effects":
            if outcome not in basic:
                refuse(f'show="standardised effects" works with outcome="numbers", "yes or no", the count outcomes '
                       f'and "positive numbers", not "{outcome}".')
            if grouped_by is not None or weights is not None or multiple or curve_for is not None or \
                    link is not None or test_type is not None:
                refuse('show="standardised effects" cannot be used with grouped_by=, weights=, multiple imputation, '
                       "curve_for=, link= or table_of_tests= yet.")
        # ---- the new outcome values
        if outcome == "yes or no (overdispersed)":
            if out_of is None:
                refuse('outcome="yes or no (overdispersed)" is for yes counts out of a number of tries, which can vary '
                       "more than the binomial allows; 0/1 rows cannot show that. Give the tries with out_of=, for "
                       'example table.explain("germinated", using=["extract"], outcome="yes or no (overdispersed)", '
                       'out_of="seeds").')
            if grouped_by is not None or link is not None or multiple or curve_for is not None or interval != "wald" \
                    or likelihood_ratio or robust or test_type is not None:
                refuse('outcome="yes or no (overdispersed)" cannot be used with grouped_by=, link=, multiple '
                       "imputation, curve_for=, interval_by=, p_value_by=, robust_errors= or table_of_tests= yet "
                       "(quasi-binomial has no likelihood).")
        if zero_part_using is not None and outcome not in ZERO_OUTCOMES:
            refuse('zero_part_using= names the columns of the zero part, for outcome="counts with many zeros", '
                   '"counts with many zeros that vary a lot", "counts in two steps" or "counts in two steps that vary '
                   'a lot".')
        # ---- weights=
        if weights is not None:
            if grouped_by is not None:
                # follow-ups 2026-12-03: the message names the parent of the route the model would take
                p_text = p_value_by.strip().lower() if isinstance(p_value_by, str) else p_value_by
                if _other_effects(effects):
                    why = ('and effects="for the whole population" yet: simplydata fits its GEE (statsmodels GEE) '
                           "without weights")
                elif outcome != "numbers" or own_slope_for is not None or crossed_with is not None or                         P_VALUE_BY.get(p_text) in DDF:
                    why = "yet (R lme4 reads weights differently)"
                else:
                    why = "yet: this mixed model is statsmodels MixedLM, which takes no weights"
                example = "" if column is None else "\nFor example, " + _call_example(
                    column, using, outcome=None if outcome == "numbers" else outcome, grouped_by=grouped_by,
                    effects=EFFECTS[1] if _other_effects(effects) else None)
                refuse(f"weights= cannot be used with grouped_by= {why}; fit without one of them." + example)
            if out_of is not None and outcome.startswith("yes or no"):
                refuse('weights= cannot be used with out_of=: R would read the weights as the number of tries. Use '
                       "out_of= alone for yes counts out of tries.")
            if outcome not in basic or outcome == "counts that vary a lot":
                refuse(f'weights= works with outcome="numbers", "yes or no", "counts", "counts (overdispersed)" and '
                       f'"positive numbers", not "{outcome}" yet.')
            # robust_errors= with weights= (2026-12-03): the sandwich of the weighted fit, statsmodels WLS for
            # least squares and R sandwich of glm(weights =) for the GLMs (_make_robust)
            if multiple or (curve_for is not None and knots is None) or test_type is not None or \
                    less_weight or matched_by is not None or interval == "profile":
                refuse("weights= cannot be used with multiple imputation, curve_for= (without with_knots=), "
                       "table_of_tests=, giving_outliers_less_weight=, matched_by= or "
                       'interval_by="profile" yet.')
        # ---- giving_outliers_less_weight=
        if less_weight:
            if outcome != "numbers":
                refuse(f'giving_outliers_less_weight= is for outcome="numbers" (robust regression), not "{outcome}".')
            if grouped_by is not None or multiple or curve_for is not None or robust or test_type is not None or \
                    show is not None or interval == "profile" or likelihood_ratio or matched_by is not None:
                refuse("giving_outliers_less_weight= cannot be used with grouped_by=, multiple imputation, "
                       "curve_for=, robust_errors=, table_of_tests=, show=, interval_by=\"profile\" or p_value_by= yet.")
            kind = {"M": "rlm", "S": "rlm-s", "MM": "rlm-mm"}[less_weight]
        # ---- with_knots=
        if knots is not None:
            if outcome not in basic:
                refuse(f'with_knots= works with outcome="numbers", "yes or no", the count outcomes and "positive '
                       f'numbers", not "{outcome}".')
            if multiple or test_type is not None or show is not None or less_weight or matched_by is not None:
                refuse("with_knots= cannot be used with multiple imputation, table_of_tests=, show=, "
                       "giving_outliers_less_weight= or matched_by= yet.")
        # ---- interval_by= and resamples=
        if resamples is not None and interval != "bootstrap":
            refuse('resamples= is the number of resamples for interval_by="bootstrap", for example '
                   'interval_by="bootstrap", resamples=9999.')
        if interval == "profile":
            if outcome not in ("yes or no", "counts", "counts that vary a lot"):
                refuse(f'interval_by="profile" works with outcome="yes or no", "counts" and "counts that vary a lot" '
                       f'(models with a likelihood); for outcome="{outcome}" the usual intervals are already exact or '
                       "there is no likelihood.")
            if grouped_by is not None or multiple or curve_for is not None or robust or test_type is not None:
                refuse('interval_by="profile" cannot be used with grouped_by=, multiple imputation, curve_for=, '
                       "robust_errors= or table_of_tests= yet.")
        if interval == "bootstrap":
            if outcome not in basic or outcome == "counts that vary a lot":
                refuse(f'interval_by="bootstrap" works with outcome="numbers", "yes or no", "counts", "counts '
                       f'(overdispersed)" and "positive numbers", not "{outcome}" yet.')
            if grouped_by is not None:
                refuse('interval_by="bootstrap" cannot be used with grouped_by=: the rows of a group would have to be '
                       "drawn together, which simplydata does not do yet.")
            if multiple or (curve_for is not None and knots is None) or robust or test_type is not None:
                refuse('interval_by="bootstrap" cannot be used with multiple imputation, curve_for= (without '
                       "with_knots=), robust_errors= or table_of_tests= yet.")
        # ---- p_value_by="likelihood ratio"
        if likelihood_ratio:
            if outcome not in ("yes or no", "counts", "counts that vary a lot"):
                refuse(f'p_value_by="likelihood ratio" works with outcome="yes or no", "counts" and "counts that vary '
                       f'a lot"; for outcome="{outcome}" the t-tests and F tests are already the ones R gives.')
            if grouped_by is not None:
                refuse('p_value_by="likelihood ratio" cannot be used with grouped_by= yet; for mixed models '
                       'p_value_by="satterthwaite" gives safer tests.')
            if multiple or curve_for is not None or robust or test_type is not None:
                refuse('p_value_by="likelihood ratio" cannot be used with multiple imputation, curve_for=, '
                       "robust_errors= or table_of_tests= yet.")
        # ---- the links of statsmodels batch 4 (4.3)
        # robust_errors= and interval= work with them (coordinator's decision 2026-12-03): statsmodels GLM
        # fit(cov_type="HC0" | "cluster") and conf_int(alpha=); see _make_robust
        if link in BATCH4_LINKS and grouped_by is not None:
            refuse(f'link="{link}" cannot be used with grouped_by= yet: a model with groups is refitted in R (lme4) or '
                   "by GEE, which do not take this link here.")
        if link in BATCH4_LINKS and interval == "profile":
            refuse(f'link="{link}" cannot be used with interval_by="profile": the parent, statsmodels GLM, gives Wald '
                   "intervals only (its conf_int() has no profile likelihood), and simplydata's profile intervals refit "
                   "the model in R, which is not done for this link. interval=90 sets the level of the Wald "
                   f'intervals, for example table.explain(..., outcome="{outcome}", link="{link}", interval=90).')
        # ---- matched_by=
        if matched_by is not None:
            if outcome not in ("yes or no", "counts", "groups"):
                refuse('matched_by= (rows matched in sets, as in a matched case-control study) goes with outcome="yes '
                       'or no" (conditional logistic regression), "counts" (conditional Poisson) or "groups" '
                       '(conditional multinomial logit): table.explain("case", using=["smoking"], outcome="yes or no", '
                       'matched_by="set").')
            if grouped_by is not None or weights is not None or out_of is not None or time is not None or \
                    link is not None or show is not None or robust or test_type is not None or curve_for is not None \
                    or interval != "wald" or likelihood_ratio or multiple:
                refuse("matched_by= works on its own for now: leave out grouped_by=, weights=, out_of=, time=, link=, "
                       "show=, robust_errors=, table_of_tests=, curve_for=, interval_by=, p_value_by= and multiple "
                       "imputation.")
        # ---- crossed_with=
        if crossed_with is not None:
            if grouped_by is None:
                refuse(f'crossed_with="{crossed_with}" is a second grouping, crossed with the first, so it needs '
                       f'grouped_by= too: table.explain("reaction_time", using=["condition"], grouped_by="subject", '
                       f'crossed_with="{crossed_with}").')
            if nested:
                refuse("crossed_with= cannot be used with groups inside groups (a list in grouped_by=) yet: give one "
                       "grouped_by= column and one crossed_with= column.")
            if (isinstance(effects, str) and effects.strip().lower() in ("for the whole population",
                                                                         "whole population", "population", "gee")):
                refuse('crossed_with= is for mixed models; effects="for the whole population" (GEE) takes one '
                       "grouping.")
            if multiple or test_type is not None or robust or (own_slope_for is not None and outcome != "numbers"):
                refuse("crossed_with= cannot be used with multiple imputation, table_of_tests= or robust_errors= yet (and "
                       'own_slope_for= only with outcome="numbers").')
            first = grouped_by[0] if isinstance(grouped_by, (list, tuple)) else grouped_by
            if crossed_with == first:
                refuse("crossed_with= names another column than grouped_by=.")
        return {"kind": kind, "columns": columns, "show": show, "method": method, "interval": interval,
                "likelihood_ratio": likelihood_ratio, "knots": knots, "resamples": resamples or 9999,
                "zero_part_using": zero_part_using, "crossed_with": crossed_with, "matched_by": matched_by}

    def _after_fit(self, model, options, seed):
        """interval_by= and p_value_by="likelihood ratio": numbers that need the fitted model."""
        fit, kind = model["fit"], model["kind"]
        if options["likelihood_ratio"]:
            from .models_extra import lr_p_values

            def deviance(X):
                return float(_glm(X, model["y"], GLM_FAMILY[kind], exposure=fit.get("exposure"),
                                  trials=fit.get("trials"), alpha=fit.get("alpha"), link=fit.get("link"),
                                  var_weights=fit.get("var_weights")).deviance)

            fit["lr_p"], fit["lr_stat"] = lr_p_values(model, deviance)
        if options["interval"] == "profile":
            from .models_r import profile_intervals

            fit["intervals"] = profile_intervals(model)
        if options["interval"] == "bootstrap":
            from .models_extra import bootstrap_effects

            fit["intervals"] = bootstrap_effects(model, self._refitter(model), options["resamples"], seed,
                                                 model.get("level", 95))

    @staticmethod
    def _refitter(model):
        """refit(rows): the same model fitted again to the rows given (for the bootstrap), its effects."""
        fit, kind, X, y = model["fit"], model["kind"], model["X"], model["y"]
        w, exposure, trials = fit.get("weights"), fit.get("exposure"), fit.get("trials")
        if kind == "quasibinomial":
            trials = np.asarray(model["fit"]["var_weights"], dtype=float)

        def pick(values, rows):
            return None if values is None else np.asarray(values)[rows]

        def refit(rows):
            from .models_extra import LostColumns, lost_columns

            lost, labels = lost_columns(X[rows], model["labels"])
            if lost:  # a rare group drew no row: refuse (bootstrap_effects says so), never a pinv answer
                raise LostColumns(lost, labels)
            if kind == "lm":
                return _least_squares(X[rows], y[rows], pick(w, rows))[0]
            if kind in ("rlm", "rlm-s", "rlm-mm"):
                from .models_extra import fit_robust

                return fit_robust(X[rows], y[rows], kind)["beta"]
            if kind == "riskratio":
                return _glm(X[rows], y[rows], "poisson").params
            if kind == "quasibinomial":
                return _glm(X[rows], y[rows] / trials[rows], "binomial", var_weights=trials[rows]).params
            return np.asarray(_glm(X[rows], y[rows], GLM_FAMILY[kind], exposure=pick(exposure, rows),
                                   trials=pick(trials, rows), link=fit.get("link"),
                                   var_weights=pick(w, rows)).params)

        return refit

    @staticmethod
    def _option_lines(model) -> list[str]:
        """The lines that say what the S3a options did, after the fit block."""
        from . import models_extra as extra

        options, fit = model.get("options") or {}, model["fit"]
        lines = []
        if options.get("weights_name"):
            lines.append(extra.weights_line(options["weights_name"], options.get("zero_weights", 0)))
        if model.get("standardised"):
            column = model["column"]
            also = f' and "{column}"' if model["outcome"] == "numbers" else ""
            lines.append(f"Standardised: every number column{also} was turned into z-scores (its average taken away, "
                         "then divided by its standard deviation) and the model was fitted again, as R "
                         'effectsize::standardize_parameters(m, method = "refit"); group columns stay as they are.')
            lines += extra.standardised_lines(model)
        if options.get("interval") == "profile":
            lines.append("Intervals: 95 % profile-likelihood intervals (the values whose log-likelihood is within 1.92 "
                         "of the best), run in R: stats::confint() of the glm; safer than Wald intervals with few rows "
                         "or effects far from 1. The p-values are "
                         + ("likelihood-ratio tests (Wald where drop1() gives none)." if options.get("likelihood_ratio")
                            else "the model's Wald z-tests."))
        if options.get("interval") == "bootstrap":
            tests = ("likelihood-ratio tests (Wald where drop1() gives none)" if options.get("likelihood_ratio")
                     else "the model's t-tests" if model["kind"] in ("lm", "quasipoisson", "gamma", "quasibinomial")
                     else "the model's Wald z-tests")
            lines.append(extra.bootstrap_line(options["resamples"], options["seed"], model["n"], tests))
        if options.get("likelihood_ratio"):
            done = fit.get("lr_p")
            wald = []
            for j in range(1, len(model["labels"])):
                if done is not None and not np.isfinite(done[j]):
                    parts = model["parts_of"][j]
                    named = (f'the groups of "{parts[0][1][0]}"' if len(parts) == 1 and parts[0][1] is not None
                             else _quoted(model["labels"][j]))
                    if named not in wald:
                        wald.append(named)
            line = ("P-values: likelihood-ratio tests: each column was left out in turn and the fit compared "
                    '(the change in deviance, chi-square with 1 df), as R drop1(m, test = "LRT").')
            if wald:
                line += (f" Wald z-tests for {_list_words(wald)}, which drop1() does not test one by one (a group "
                         "column's whole test above is a likelihood-ratio test; a column inside an interaction is "
                         "not tested alone).")
            lines.append(line)
        if model["kind"] in ("rlm", "rlm-s", "rlm-mm"):
            rows = np.flatnonzero(model["keep"])
            lines += extra.huber_lines(model, rows)
        if model.get("splines"):
            named = _list_words(_quoted(s) for s in model["splines"])
            lines.append(f"Curve: {named} follows a natural cubic spline, its pieces joined at knots (the points where "
                         "the pieces of the curve join) placed at the quantiles of the values, from patsy cr(), the "
                         "same curve as R splines::ns(). The test of the whole curve asks whether the column matters "
                         "at all, not whether it bends. Its own numbers mean little; a picture shows its shape: "
                         "chart.draw_dots(...) with chart.draw_smooth_line().")
        return lines

    def _explain_matched(self, step, column, matched_by, terms, pieces, variables, raw, kinds, keep,
                         outcome="yes or no"):
        """Conditional logistic regression for matched sets (statsmodels ConditionalLogit, R survival::clogit()); with
        outcome="counts" or "groups" conditional Poisson or multinomial logit (statsmodels batch 4, 4.8)."""
        from scipy import stats

        from .models_extra import constant_within_sets, fit_conditional_logit, informative_sets
        from .models_families import useful_sets

        self._need_statsmodels()
        sets_all = np.array(_labels_apart(matched_by, raw[matched_by][keep]), dtype=object)
        groups_of_outcome = None
        if outcome == "yes or no":
            y_all, yes_words = self._outcome_values(column, "yes or no", raw[column][keep], kinds[column])
            useful = informative_sets(y_all, sets_all)
            why, who = "have no yes or no no", "R clogit() does"
        else:
            if outcome == "counts":
                y_all, yes_words = self._outcome_values(column, "counts", raw[column][keep], kinds[column])
            else:
                from .models_more import outcome_codes

                y_all, groups_of_outcome = outcome_codes(column, "groups", raw[column][keep], kinds[column], None)
                yes_words = None
            useful = useful_sets(y_all, sets_all)
            why = f'have the same "{column}" in every row'
            who = f"statsmodels Conditional{'Poisson' if outcome == 'counts' else 'MNLogit'} does"
        dropped_sets = len(set(sets_all.tolist())) - len(set(sets_all[useful].tolist()))
        if dropped_sets:
            print(f'Note: {dropped_sets} sets of "{matched_by}" {why}, so they say nothing about the '
                  f"effects and were left out ({int((~useful).sum())} rows), as {who}.")
        rows = np.flatnonzero(keep)[useful]
        keep = np.zeros(len(keep), dtype=bool)
        keep[rows] = True
        y, sets = y_all[useful], sets_all[useful]
        if groups_of_outcome is not None:  # the groups left after the sets that say nothing, coded 0, 1, ... again
            present = sorted(set(y.tolist()))
            groups_of_outcome = [groups_of_outcome[int(c)] for c in present]
            y = np.array([present.index(c) for c in y.tolist()], dtype=float)
            if len(present) < 3:
                raise SimplydataError(f'matched_by= with outcome="groups" needs 3 or more groups of "{column}" in the '
                                      "sets that say something; for 2 groups use outcome=\"yes or no\".")
        if not len(y) or len(set(sets.tolist())) < 2:
            need = "both a yes and a no" if outcome == "yes or no" else f'more than one "{column}"'
            raise SimplydataError(f'matched_by="{matched_by}" needs at least 2 sets with {need}.')
        data = {name: raw[name][keep] for name in variables}
        levels = {}
        for name in variables:
            if kinds[name] == "group":
                found = self._group_levels(name, data[name])
                if len(found) < 2:
                    raise SimplydataError(f'The group column "{name}" has only one group in the rows used, so it '
                                          "cannot explain anything. Leave it out of using=.")
                levels[name] = found
        X, labels, owner, parts_of = _design(data, kinds, levels, terms)
        X, labels, owner, parts_of = X[:, 1:], labels[1:], owner[1:], parts_of[1:]
        flat = constant_within_sets(X, labels, sets)
        if flat:
            raise SimplydataError(f"{_list_words(_quoted(f) for f in flat)} {'does' if len(flat) == 1 else 'do'} not "
                                  f'change within any set of "{matched_by}", so {"its" if len(flat) == 1 else "their"} '
                                  "effect cannot be estimated: each set is compared only with itself. Leave "
                                  f"{'it' if len(flat) == 1 else 'them'} out of using= (a matched design already "
                                  "allows for it).")
        if np.linalg.matrix_rank(X) < X.shape[1]:
            raise SimplydataError(self._rank_problem(np.column_stack([np.ones(len(y)), X]), [INTERCEPT] + labels))
        if outcome != "yes or no":
            from .models_families import explain_matched

            model = dict(kind="conditional", X=X, y=y, sets=sets, labels=labels, owner=owner, parts_of=parts_of,
                         terms=terms, levels=levels, kinds=kinds, n=len(y), yes_words=None, groups=None, keep=keep,
                         outcome=outcome, variables=variables, column=column, data=data)
            return explain_matched(self, model, matched_by, pieces, outcome, groups_of_outcome)
        fit = fit_conditional_logit(X, y, sets)
        model = dict(kind="clogit", X=X, y=y, labels=labels, owner=owner, parts_of=parts_of, terms=terms, levels=levels,
                     kinds=kinds, n=len(y), yes_words=yes_words, groups=None, keep=keep, outcome="yes or no",
                     variables=variables, column=column, data=data, fit=fit)
        se = np.sqrt(np.diag(fit["cov"]))
        beta = fit["beta"]
        stat = beta / se
        p = 2 * stats.norm.sf(np.abs(stat))
        coef = dict(beta=beta, se=se, stat=stat, p=p, low=beta - Z95 * se, high=beta + Z95 * se, name="z",
                    df=np.full(len(beta), math.nan))
        count = len(set(sets.tolist()))
        print(f'Explaining "{column}" from {_list_words(_quoted(v) for v in variables)} within {count} matched sets of '
              f'"{matched_by}" ({len(y)} rows). Each odds ratio below compares rows of the same set and holds the other '
              "columns fixed:")
        for j in range(len(labels)):
            print(self._term_sentence(model, j, beta[j], coef["low"][j], coef["high"][j], p[j]))
        tests = []
        for index, term in enumerate(terms):
            columns = np.flatnonzero(owner == index)
            if len(columns) < 2 or any(set(term) < set(other) for other in terms):
                continue
            smaller = fit_conditional_logit(np.delete(X, columns, axis=1), y, sets)
            change = 2 * (fit["loglik"] - smaller["loglik"])
            test = dict(term=" : ".join(term), name="chi-square", stat=change, df=float(len(columns)),
                        p=float(stats.chi2.sf(change, len(columns))), test="likelihood-ratio test")
            tests.append(test)
            print(f'  {test["term"]}, all groups together: likelihood-ratio test (chi-square = {_num(change)}, df = '
                  f"{len(columns)}); {_p_clause(test['p'], 'the groups truly did not differ')}.")
        formula = f"{_r_name(column)} ~ " + " + ".join(pieces) + f" + strata({_r_name(matched_by)})"
        print(f'Method: conditional logistic regression, as R survival::clogit({formula}, method = "exact") '
              f"(statsmodels ConditionalLogit, the exact conditional likelihood); {yes_words}. Each set is compared "
              "only with itself, so there is no intercept, and a column that does not change within sets cannot be "
              "estimated. Wald 95 % intervals and z-tests, as R summary(clogit).")
        k = X.shape[1]
        change = 2 * (fit["loglik"] - fit["llnull"])
        whole = float(stats.chi2.sf(change, k))
        print(f"The model as a whole (likelihood-ratio chi-square = {_num(change)}, df = {k}): "
              f"{_p_clause(whole, 'none of the columns truly mattered')}.")
        from statsmodels.tools import eval_measures as measures

        aic = float(measures.aic(fit["loglik"], len(y), k))
        print(f"How well it fits: AIC {_num(aic)} of the conditional likelihood: smaller is better, but only to compare "
              "models of the same rows and sets.\nMethod: AIC as R AIC(clogit).")
        events = int(min(y.sum(), len(y) - y.sum()))
        if k and events / k < ROWS_PER_EFFECT:
            print(f"Note: only {events} rows in the smaller of yes and no for {_effects(k)}; with fewer than "
                  f"{ROWS_PER_EFFECT} per effect the results are unstable. Use fewer columns.")
        self._closing(p)
        return self._term_table(model, coef, tests)

    @staticmethod
    def _read_nested(step, grouped_by, own_slope_for, p_value_by, effects, robust, test_type, column=None,
                     using=None, outcome="numbers"):
        """grouped_by=["school", "class"]: classes inside schools, (1 | school/class), or with effects="for the whole
        population" statsmodels GEE with the Nested structure (statsmodels batch 7, 7.3). Gives (outer, inner)."""
        if not isinstance(grouped_by, (list, tuple)):
            return grouped_by, None
        if len(grouped_by) == 1:
            return grouped_by[0], None
        if len(grouped_by) != 2 or not all(isinstance(g, str) for g in grouped_by) or grouped_by[0] == grouped_by[1]:
            example = ""
            if column is not None and len(grouped_by) > 2 and all(isinstance(g, str) for g in grouped_by) and                     grouped_by[0] != grouped_by[1]:  # follow-ups 2026-12-03: the first two, outer first, to copy
                text = str(effects).strip().lower() if isinstance(effects, str) else effects
                example = "\nFor example, " + _call_example(
                    column, using, outcome=None if outcome == "numbers" else outcome, grouped_by=list(grouped_by[:2]),
                    effects=EFFECTS[1] if EFFECT_SPELLINGS.get(text, text) == EFFECTS[1] else None)
            raise SimplydataError('grouped_by= takes one column, or two for groups inside groups, the outer one first: '
                                  'grouped_by=["school", "class"] (classes inside schools).' + example)
        text = str(effects).strip().lower() if isinstance(effects, str) else effects
        if own_slope_for is not None or str(p_value_by).lower() not in ("wald", "wald z", "z") or \
                EFFECT_SPELLINGS.get(text, text) not in EFFECTS or robust or test_type is not None:
            example = ""
            if column is not None:
                example = "\nFor example, " + _call_example(column, using, grouped_by=list(grouped_by))
            raise SimplydataError("Groups inside groups (a list in grouped_by=) work with the plain mixed model and "
                                  'with GEE (effects="for the whole population") for now: leave out own_slope_for=, '
                                  "p_value_by=, robust_errors= and table_of_tests=." + example)
        return grouped_by[0], grouped_by[1]

    def _inner_column(self, inner):
        """The inner group column of grouped_by=[outer, inner] as labels, with its empty cells."""
        values = self._frame[inner].to_list()
        return (np.array(values, dtype=object), np.array([_missing(v) for v in values], dtype=bool), "group")

    @staticmethod
    def _check_grouping(step, outcome, grouped_by, own_slope_for, p_value_by, effects, within_groups, variables,
                        kinds, column="marks", in_order=None):
        """Check own_slope_for=, p_value_by=, effects= and within_groups=; a dict for the fit (empty: the usual)."""
        text = str(p_value_by).strip().lower() if isinstance(p_value_by, str) else p_value_by
        if text not in P_VALUE_BY:
            raise SimplydataError(f'p_value_by= is "wald" (the default, Wald z-tests), "satterthwaite" (also "few '
                                  'groups": t-tests as R lmerTest), "kenward-roger" (also "few groups, adjusted '
                                  'errors": t-tests with Kenward-Roger\'s adjusted errors, R lmerTest with pbkrtest) or '
                                  '"likelihood ratio" (yes or no and counts, without grouped_by=), not '
                                  f'{p_value_by!r}.')
        p_value_by = P_VALUE_BY[text]
        text = str(effects).strip().lower() if isinstance(effects, str) else effects
        effects = EFFECT_SPELLINGS.get(text, text)
        if effects not in EFFECTS:
            raise SimplydataError(f'effects= is "for the average group" (the default, a mixed model) or "for the '
                                  f'whole population" (GEE), not {effects!r}.')
        text = str(within_groups).strip().lower() if isinstance(within_groups, str) else within_groups
        within = WITHIN_SPELLINGS.get(text, text)
        if within not in WITHIN_GROUPS:
            # statsmodels batch 7 checks: the field names of the other structures lead to their simplydata form
            ordinal = outcome == "ordered groups"
            hint, value, groups = {
                "nested": (" Groups inside groups are a list in grouped_by=, the outer one first.", None,
                           [grouped_by or "school", "class"]),
                "m-dependent": (' Correlations up to a longest gap (m-dependent, statsmodels Stationary) are '
                                'within_groups="by gap in time" with rows_back=.', "by gap in time", None),
                "global odds ratio": (' The global odds ratio (statsmodels GlobalOddsRatio) is within_groups="alike" '
                                      'with outcome="ordered groups".', "alike", None)}.get(text, ("", None, None))
            value = value or ("independent" if ordinal else "each pair its own")
            raise SimplydataError(f'within_groups= is "alike" (the default), "in time order", "independent", "each '
                                  f'pair its own" or "by gap in time", not {within_groups!r}.{hint}\nFor example, '
                                  + _call_example(column, variables or None,
                                                  outcome=None if outcome == "numbers" else outcome,
                                                  in_order=in_order if ordinal else None,
                                                  grouped_by=groups or grouped_by or "school",
                                                  effects="for the whole population",
                                                  within_groups=None if groups or value == "alike" else value))
        slopes = [own_slope_for] if isinstance(own_slope_for, str) else own_slope_for
        given = [name for name, used in (("own_slope_for=", slopes is not None),
                                         (f'p_value_by="{p_value_by}"', p_value_by != "wald"),
                                         ('effects="for the whole population"', effects != EFFECTS[0]),
                                         ("within_groups=", within != "alike")) if used]
        if grouped_by is None:
            if p_value_by == "kenward-roger" and outcome != "numbers":
                raise SimplydataError('Kenward-Roger is for mixed models of numbers (outcome="numbers" with '
                                      f'grouped_by=), not for outcome="{outcome}". Leave out p_value_by=.')
            if p_value_by == "kenward-roger":
                raise SimplydataError('Kenward-Roger is for mixed models (grouped_by=, rows that belong together), '
                                      "where it corrects the tests for having few groups; a model without groups has "
                                      "no groups to correct for. Leave out p_value_by=, or add "
                                      "grouped_by=, for example " + _call_example(column, variables or None,
                                                                                    grouped_by="school",
                                                                                    p_value_by="kenward-roger"))
            if given:
                raise SimplydataError(f"{_list_words(given)} {'goes' if len(given) == 1 else 'go'} with grouped_by=, "
                                      'for rows that belong together, for example grouped_by="school".')
            return {}
        if within != "alike" and effects == EFFECTS[0]:
            raise SimplydataError('within_groups= goes with effects="for the whole population" (GEE); a mixed model '
                                  "takes the likeness of rows in a group from its own starting level.\nFor example, "
                                  + _call_example(column, variables or None,
                                                  outcome=None if outcome == "numbers" else outcome,
                                                  in_order=in_order, grouped_by=grouped_by,
                                                  effects="for the whole population", within_groups=within))
        if effects == EFFECTS[1]:
            if slopes is not None or p_value_by != "wald":
                raise SimplydataError('own_slope_for= and p_value_by= are for the mixed model (effects="for the '
                                      'average group"), not for GEE.')
            return {"effects": effects, "corr": WITHIN_GROUPS[within]}
        if p_value_by in DDF and outcome != "numbers":
            raise SimplydataError(f'p_value_by="{p_value_by}" is for outcome="numbers"; mixed models for yes/no and '
                                  "counts give Wald z-tests, as R lme4::glmer().")
        if slopes is not None:
            if not isinstance(slopes, (list, tuple)) or not slopes or not all(isinstance(v, str) for v in slopes):
                raise SimplydataError('own_slope_for= is a number column in using=, for example own_slope_for="hours".')
            for name in slopes:
                if name not in variables:
                    raise SimplydataError(f'own_slope_for="{name}" needs "{name}" in using= too: each group gets its '
                                          "own slope around the common one.")
                if kinds[name] != "number":
                    raise SimplydataError(f'own_slope_for="{name}": "{name}" holds groups; own slopes are for number '
                                          "columns.")
        if slopes is None and p_value_by == "wald":
            return {}
        return {"effects": effects, "slopes": list(slopes or []), "ddf": DDF.get(p_value_by)}

    @staticmethod
    def _check_smooth(smooth_for, outcome, terms, kinds, raw, grouped_by, empty_cells, robust, test_type, time,
                      out_of, link, in_order, keep, knots=False):
        """curve_for=: number columns of using= that get a smooth curve (R mgcv s()), or with knots=True a natural
        spline (with_knots=, whose other options are checked in _read_options); gives the list."""
        smooth = [smooth_for] if isinstance(smooth_for, str) else smooth_for
        if not isinstance(smooth, (list, tuple)) or not smooth or not all(isinstance(s, str) for s in smooth):
            raise SimplydataError('curve_for= names the number columns of using= that may follow a curve, for '
                                  'example curve_for="hours".')
        if outcome not in ("numbers", "yes or no", "counts") and not knots:
            raise SimplydataError('curve_for= works with outcome="numbers", "yes or no" and "counts" (with with_knots=, '
                                  'also with "counts (overdispersed)", "counts that vary a lot" and "positive '
                                  'numbers").')
        if grouped_by is not None or empty_cells != "leave out" or robust or test_type is not None or \
                time is not None or out_of is not None or link is not None or in_order is not None:
            raise SimplydataError("curve_for= cannot be used with grouped_by=, multiple imputation, robust_errors=, "
                                  "table_of_tests=, time=, out_of= or link= yet; with with_knots=3 (a natural spline) it "
                                  "can, except for multiple imputation and table_of_tests=.")
        alone = {term[0] for term in terms if len(term) == 1}
        for name in smooth:
            if name not in alone or any(name in term for term in terms if len(term) > 1):
                raise SimplydataError(f'curve_for="{name}" must be a column of using= on its own (not in an '
                                      "interaction).")
            if kinds[name] != "number":
                raise SimplydataTypeError(f'curve_for="{name}" needs a column of numbers; "{name}" holds groups.')
            found = len(set(raw[name][keep].tolist()))  # on the rows the model uses, as R mgcv counts them
            if found < 10:
                raise SimplydataError(f'curve_for="{name}" needs at least 10 different values to draw a smooth '
                                      f"curve (R mgcv's default); \"{name}\" has {found} in the rows used.")
        return list(dict.fromkeys(smooth))

    @staticmethod
    def _cyclic_ends(smooth, period, model):
        """explain(curve_for=, repeats_every=P): the ends of mgcv's cyclic ("cc") curve, one period apart, starting
        half the smallest gap between the different values before the first value (owner decision 2026-12-03): for
        months 1 to 12, c(0.5, 12.5), as mgcv documents."""
        if isinstance(period, bool) or not isinstance(period, (int, float)) or not period > 0:
            raise SimplydataError("repeats_every= is the length of one cycle in the units of the curve's column, a "
                                  "number above 0, such as repeats_every=12 for months 1 to 12.")
        if len(smooth) != 1:
            raise SimplydataError("repeats_every= makes one curve cyclic; give curve_for= one column.")
        name = smooth[0]
        values = np.unique(np.asarray(model["data"][name], dtype=float))
        if len(values) < 2:
            raise SimplydataError(f'"{name}" needs at least two different values for a curve.')
        gap = float(np.diff(values).min())
        low = float(values[0]) - gap / 2
        high = low + float(period)
        if values[-1] >= high:
            raise SimplydataError(f'"{name}" goes from {_num(values[0])} to {_num(values[-1])}, more than one cycle of '
                                  f"repeats_every={period:g}; give the length of one cycle in the units of \"{name}\".")
        return {name: (low, high)}

    def _explain_gam(self, model, pieces, smooth):
        """A generalised additive model, R mgcv::gam() itself: the other columns as in explain(), and a smooth
        curve (thin plate regression spline, smoothness chosen by REML) for each column of smooth."""
        from scipy import stats

        from .models_more import endless_note, fit_line
        from .models_r import gam_r

        out = gam_r(model, smooth)
        keep = [j for j, label in enumerate(model["labels"]) if label not in smooth]
        part = dict(model, X=model["X"][:, keep], labels=[model["labels"][j] for j in keep],
                    parts_of=[model["parts_of"][j] for j in keep], owner=np.asarray(model["owner"])[keep])
        beta, se = np.atleast_1d(out["beta"]).astype(float), np.atleast_1d(out["se"]).astype(float)
        p, stat = np.atleast_1d(out["p"]).astype(float), np.atleast_1d(out["stat"]).astype(float)
        numbers = model["outcome"] == "numbers"
        df = float(np.atleast_1d(out["df_resid"])[0])
        q = float(stats.t.ppf(0.975, df)) if numbers else Z95  # as R summary.gam(): t for numbers, z otherwise
        coef = dict(beta=beta, se=se, stat=stat, p=p, low=beta - q * se, high=beta + q * se,
                    name="t" if numbers else "z", df=np.full(len(beta), df if numbers else math.nan))
        column = model["column"]
        others = [v for v in model["variables"] if v not in smooth]
        what = {"numbers": "effect", "yes or no": "odds ratio", "counts": "rate ratio"}[model["outcome"]]
        print(f'Explaining "{column}" from {_list_words(_quoted(v) for v in model["variables"])} ({model["n"]} rows), '
              f"with a smooth curve for {_list_words(_quoted(s) for s in smooth)}"
              + (f". Each {what} below holds the other columns fixed:" if others else ":"))
        scale = {"numbers": f'"{column}"', "yes or no": "log-odds of yes", "counts": "log of the expected count"}
        print(f"  intercept: {_num(beta[0])}, the average {scale[model['outcome']]} on the curves (each smooth curve "
              "averages 0)" + (", with the other number columns at 0 and the group columns at their baseline." if
                               others else "."))
        for j in range(1, len(part["labels"])):
            print(self._term_sentence(part, j, beta[j], coef["low"][j], coef["high"][j], p[j]))
        edf = np.atleast_1d(out["edf"]).astype(float)
        sstat, sp = np.atleast_1d(out["sstat"]).astype(float), np.atleast_1d(out["sp"]).astype(float)
        test_name = "F" if numbers else "chi-square"
        rows = []
        cyclic = model.get("cyclic") or {}
        for name, e, s, pv in zip(out["sname"], edf, sstat, sp):
            # a cyclic curve joins its own start, so it cannot be a straight line: its simplest form is flat
            simplest = "0 would be flat" if name in cyclic else "1 would be a straight line"
            print(f'  "{name}" as a smooth curve: {_num(e)} effective degrees of freedom ({simplest}); '
                  f"is the curve flat? {test_name} = {_num(s)}: "
                  f"{_p_clause(pv, 'the curve were truly flat')}.")
            rows.append({"term": f"s({name})", "effective degrees of freedom": float(e),
                         "statistic name": test_name, "statistic": float(s), "p-value": float(pv)})
        family = {"numbers": "gaussian", "yes or no": "binomial", "counts": "poisson"}[model["outcome"]]
        right = [(f"s({_r_name(x)}, bs = \"cc\")" if x in cyclic else f"s({_r_name(x)})") if x in smooth else x
                 for x in pieces]
        for name, (low, high) in cyclic.items():
            print(f'"{name}" follows a cyclic curve whose end joins its start: its ends are {low:g} and '
                  f"{high:g}, one cycle of {high - low:g} apart, starting half the smallest gap between its "
                  f"values before the first value (mgcv knots = list({_r_name(name)} = c({low:g}, {high:g}))).")
        formula = f"{_r_name(column)} ~ " + " + ".join(right)
        yes = f"; {model['yes_words']}" if model.get("yes_words") else ""
        print(f'Method: generalised additive model, run in R: mgcv::gam({formula}, family = {family}, method = '
              f'"REML"{", knots = ..." if cyclic else ""}) ('
              f'{"cyclic cubic regression splines" if cyclic else "thin plate regression splines"}, the smoothness '
              f"chosen by REML){yes}. The other effects with "
              f"{'t' if numbers else 'Wald z'}-tests and 95 % intervals, the curves with the approximate tests of "
              "R summary.gam().")
        rsq, dev = float(np.atleast_1d(out["rsq"])[0]), float(np.atleast_1d(out["dev"])[0])
        if numbers:
            start = f"adjusted R squared {rsq:.3f}, and {dev * 100:.1f} % of the deviance explained"
            how = "adjusted R squared and deviance explained as R summary.gam()"
        else:  # for yes or no and counts the deviance explained is a pseudo R squared, never "explains X %"
            start = f"deviance explained {dev:.3f} (a pseudo R squared; 0 = no better than no columns)"
            how = "deviance explained as R summary.gam()"
        print(fit_line({"aic": float(np.atleast_1d(out["aic"])[0]), "bic": float(np.atleast_1d(out["bic"])[0])},
                       start=start, method=how))
        note = None if numbers else endless_note(part, beta, se, f"the {what}")
        if note:
            print(note)
        print("Note: chart.draw_dots(...) with chart.draw_smooth_line() gives a rough idea of a curve's shape; it is "
              "another smoother, drawn through the dots as they are, not this model's curve.")
        self._closing(list(p[1:]) + list(sp))
        return self._term_table(part, coef, [], more_rows=rows)

    @staticmethod
    def _check_robust(robust, outcome, grouped_by, empty_cells, test_type):
        if not isinstance(robust, bool):
            raise SimplydataError(f"robust_errors= is True or False, not {robust!r}.")
        if not robust:
            return
        if grouped_by is not None:
            raise SimplydataError('robust_errors=True is for models without grouped_by=. For rows in groups, '
                                  'effects="for the whole population" (GEE) gives robust standard errors that allow '
                                  'for the groups.')
        if outcome in MORE_OUTCOMES + EXPLAIN_ONLY:
            raise SimplydataError(f'robust_errors=True works with outcome="numbers", "yes or no", the count outcomes and '
                                  f'"positive numbers", not "{outcome}".')
        if empty_cells != "leave out" or test_type is not None:
            raise SimplydataError("robust_errors=True cannot be used with multiple imputation or table_of_tests= yet.")

    def _changes_in_chance(self, model):
        """show="changes in chance" (outcome="yes or no"): the average marginal effects of the logistic model, how
        much the chance of yes changes for one more of each column, averaged over the rows (statsmodels Logit
        get_margeff(at="overall", dummy=True): a group column's effect is the change from its first group, as R
        marginaleffects avg_slopes(); standard errors by the delta method)."""
        import statsmodels.api as sm

        from .risk_words import _rows_table

        labels, owner = model["labels"], model["owner"]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fitted = sm.Logit(np.asarray(model["y"], dtype=float), np.asarray(model["X"], dtype=float)).fit(disp=0)
            margins = fitted.get_margeff(at="overall", method="dydx", dummy=True)
        frame = margins.summary_frame()
        rows, lines = [], []
        names = labels[1:]
        for i, name in enumerate(names):
            change, se, z, p, low, high = (float(v) for v in frame.iloc[i, :6])
            rows.append({"term": name, "change in chance": change, "standard error": se, "statistic": z,
                         "p-value": p, "95 % CI low": low, "95 % CI high": high})
            group = "(" in name and name.endswith(")") and " : " not in name
            what = (f'"{name[:name.index(" (")]}" = {name[name.index("(") + 1:-1]} instead of the first group'
                    if group else f'one more "{name}"')
            lines.append(f"  {what}: {'+' if change >= 0 else ''}{_num(change * 100)} percentage points "
                         f"(95 % CI {_num(low * 100)} to {_num(high * 100)}; {_p_shown(p)})")
        print(f'How much the chance that "{model["column"]}" is yes changes, on average over the {model["n"]} rows '
              "(average marginal effects):")
        for line in lines:
            print(line)
        print("Method: logistic regression (R glm(family = binomial)), then the change in the chance of yes for each "
              "row, averaged over the rows, as R marginaleffects avg_slopes() and statsmodels get_margeff(at="
              '"overall"); a group column changes from its first group; intervals and p-values by the delta method.')
        backend = self._frame.implementation
        return _rows_table(lambda d: self._new_table(nw.from_dict(d, backend=backend)), rows)

    def _robust_how(self, robust):
        """robust_errors= read: (kind, column). True is ("HC3", None); "HC0" ... "HC3" the sandwich kind (statsmodels
        cov_type, R vcovHC(type = )); a column name ("cluster", column), as statsmodels cov_type="cluster" with
        groups= that column and R sandwich::vcovCL(m, cluster = ~column)."""
        if robust is False or robust is True or robust is None:
            return ("HC3", None) if robust else (None, None)
        if isinstance(robust, (list, tuple)):
            return self._robust_pair(list(robust))
        if isinstance(robust, str):
            if robust.strip().upper() in ROBUST_KINDS:
                return robust.strip().upper(), None
            if robust.strip().lower() in IN_TIME_ORDER and robust not in self._columns:
                return "HAC", None
            if robust in self._columns:
                return "cluster", robust
            raise SimplydataError(f'robust_errors= is True or False, a column whose rows may be alike (such as '
                                  f'robust_errors="school": cluster-robust errors), "in time order" (Newey-West), a '
                                  f'list such as ["firm", "year"], or one of '
                                  f'{_list_words(repr(k) for k in ROBUST_KINDS)}; "{robust}" is not a column of the '
                                  f"table. Columns: {', '.join(map(str, self._columns))}.")
        raise SimplydataError(f"robust_errors= is True or False, a column name such as robust_errors=\"school\", "
                              f"\"in time order\" or a list of two such as [\"firm\", \"year\"]; not {robust!r}.")

    def _robust_pair(self, items):
        """robust_errors=["firm", "year"] (two-way clusters) or ["firm", "in time order"] (Newey-West within each
        firm): statsmodels batch 2 (approved 2026-12-03, 2.9). Each item keeps its meaning: a column = cluster."""
        example = 'robust_errors=["firm", "year"] or robust_errors=["firm", "in time order"]'
        if len(items) != 2 or not all(isinstance(i, str) for i in items):
            raise SimplydataError(f"robust_errors= takes a list of two: two columns, or a column and \"in time order\", "
                                  f"such as {example}; not {items!r}.")
        timed = [i for i in items if i.strip().lower() in IN_TIME_ORDER and i not in self._columns]
        columns = [i for i in items if i not in timed]
        for name in columns:
            if name not in self._columns:
                raise SimplydataError(f'robust_errors= names "{name}", which is not a column of the table. Columns: '
                                      f"{', '.join(map(str, self._columns))}. For example, {example}.")
        if len(timed) == 2 or (len(columns) == 2 and columns[0] == columns[1]):
            raise SimplydataError(f"robust_errors= takes two different items, such as {example}; not {items!r}.")
        return ("hac-panel", (columns[0],)) if timed else ("two-way", (columns[0], columns[1]))

    def _make_robust(self, model, how=("HC3", None), groups=None, rows_back=None):
        """Robust (sandwich) standard errors in place of the usual ones. Least squares: statsmodels OLS(cov_type=)
        ("HC3" by default; "cluster" with groups=, which is R sandwich::vcovCL(m, cluster = ~school, type = "HC1")).
        GLMs: R sandwich itself (vcovHC(type = ) or vcovCL(cluster = )), since statsmodels' GLM gives HC0 when HC3
        is asked for."""
        fit = model["fit"]
        kind, column = how
        if kind in ("HAC", "two-way", "hac-panel"):
            return self._make_time_robust(model, kind, column, groups, rows_back)
        if kind == "cluster":
            _labels_apart(column, groups.tolist())
            found = len(set(groups.tolist()))
            if found < 2:
                raise SimplydataError(f'robust_errors="{column}" needs at least 2 groups in "{column}"; the rows used '
                                      f"have {found}.")
        if fit.get("link") in BATCH4_LINKS:
            # coordinator's decision 2026-12-03: the parent is statsmodels GLM, refitted with its own sandwich,
            # cov_type="HC0" or "cluster" (with statsmodels' small-sample correction)
            options = ({"cov_type": "cluster", "cov_kwds": {"groups": np.unique(groups.astype(str),
                                                                                 return_inverse=True)[1]}}
                       if kind == "cluster" else {"cov_type": "HC0"})
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with np.errstate(all="ignore"):
                    result = fit["result"].model.fit(method="IRLS", tol=1e-10, maxiter=50, **options)
            fit["cov"] = np.asarray(result.cov_params())
            fit["robust_statsmodels"] = True
        elif model["kind"] == "lm":
            if kind == "cluster":
                codes = np.unique(groups.astype(str), return_inverse=True)[1]
                result = _least_squares_model(model).fit(method="qr", cov_type="cluster", cov_kwds={"groups": codes},
                                                         use_t=True)
                # statsmodels' own t-tests and F tests with cluster errors: groups - 1 degrees of freedom
                # (df_resid_inference), as Cameron and Miller (2015) advise with few groups; R lmtest::coeftest(m,
                # vcov. = vcovCL(m, cluster = ~school), df = groups - 1)
                fit["robust_df"] = float(result.df_resid_inference)
            else:
                result = _least_squares_model(model).fit(method="qr", cov_type=kind)
            fit["cov"] = np.asarray(result.cov_params())
            fit["robust_result"] = result  # its f_test() for test_whether= (book gaps, batch E2)
        else:
            from .models_r import robust_cov

            fit["cov"] = robust_cov(model, kind, None if groups is None else groups.astype(str))
        fit["robust"] = True
        fit["robust_how"] = (kind, column, None if groups is None else len(set(groups.tolist())))

    @staticmethod
    def _make_time_robust(model, kind, columns, groups, rows_back):
        """statsmodels batch 2 (approved 2026-12-03): robust_errors="in time order" (2.8, statsmodels OLS
        cov_type="HAC", Bartlett weights, no small-sample correction: R sandwich::NeweyWest(prewhite = FALSE, adjust =
        FALSE)), ["a", "b"] (2.9, cov_type="cluster" with both columns, statsmodels cov_cluster_2groups: R
        sandwich::vcovCL(cluster = ~a + b)) and ["a", "in time order"] (2.9, cov_type="hac-panel", cov_nw_panel)."""
        fit, n = model["fit"], model["n"]
        lag = rows_back
        if kind != "two-way" and lag is None:
            # the default of statsmodels sandwich_covariance.S_hac_simple (Newey and West 1994)
            lag = int(np.floor(4 * (n / 100.0) ** (2.0 / 9.0)))
        found = None
        if kind == "HAC":
            result = _least_squares_model(model).fit(method="qr", cov_type="HAC", cov_kwds={"maxlags": lag})
        else:
            for j, name in enumerate(columns):
                _labels_apart(name, groups[:, j].tolist())
            codes = np.column_stack([np.unique(groups[:, j].astype(str), return_inverse=True)[1]
                                     for j in range(groups.shape[1])])
            found = [len(set(codes[:, j].tolist())) for j in range(codes.shape[1])]
            for name, count in zip(columns, found):
                if count < 2:
                    raise SimplydataError(f'robust_errors= needs at least 2 groups in "{name}"; the rows used have '
                                          f"{count}.")
            if kind == "two-way":
                result = _least_squares_model(model).fit(method="qr", cov_type="cluster",
                                                         cov_kwds={"groups": codes}, use_t=True)
                # statsmodels' t-tests with two-way clusters: the smaller number of groups - 1 degrees of freedom
                fit["robust_df"] = float(result.df_resid_inference)
            else:
                code = codes[:, 0]
                if int(np.sum(code[1:] != code[:-1])) + 1 != found[0]:
                    raise SimplydataError(f'robust_errors=["{columns[0]}", "in time order"] needs the rows of each '
                                          f'"{columns[0]}" together, in time order; sort the table first, for example '
                                          f'table.sort_by("{columns[0]}", "week") with your time column.')
                result = _least_squares_model(model).fit(method="qr", cov_type="hac-panel",
                                                         cov_kwds={"groups": code, "maxlags": lag})
                fit["robust_shortest"] = int(np.bincount(code).min())
        fit["cov"] = np.asarray(result.cov_params())
        fit["robust_result"] = result  # its f_test() for test_whether= (book gaps, batch E2)
        fit["robust"] = True
        fit["robust_how"] = (kind, columns, found)
        fit["robust_lag"] = (lag, rows_back is None)

    @staticmethod
    def _check_link(step, outcome, link, grouped_by, empty_cells):
        if link is None:
            return
        allowed = LINKS.get(outcome)
        if not allowed:
            raise SimplydataError(f'link= works with outcome="yes or no", "counts", "counts that vary a lot", '
                                  f'"positive numbers", "positive numbers with a long tail" or "positive numbers or '
                                  f'zero", not "{outcome}".')
        if link not in allowed:
            raise SimplydataError(f'link= for outcome="{outcome}" is one of {_list_words(repr(a) for a in allowed)} '
                                  f'("{allowed[0]}" is the default), not {link!r}.')
        if link != allowed[0] and empty_cells != "leave out":
            raise SimplydataError("link= cannot be used with multiple imputation yet.")
        if link != allowed[0] and grouped_by is not None and outcome == "positive numbers":
            raise SimplydataError('grouped_by= works with outcome="numbers", "yes or no" or "counts".')

    def _explain_more(self, step, column, outcome, terms, pieces, variables, raw, kinds, keep, in_order,
                      options=None, level=95):
        """Ordered groups, groups, shares, the zero-inflated and two-step counts (table/models_more.py). level= is
        interval= (taken by the ordered groups only)."""
        from .models_more import explain_more

        model = self._more_model(step, column, outcome, terms, variables, raw, kinds, keep, in_order)
        model["level"] = level
        model["family"] = (options or {}).get("family")
        zero = (options or {}).get("zero_part_using")
        if zero is not None:
            zero_terms, zero_pieces = _read_using(step, zero, self._columns)
            zero_variables = list(dict.fromkeys(name for term in zero_terms for name in term))
            data = {name: raw[name][keep] for name in zero_variables}
            levels = {}
            for name in zero_variables:
                if kinds[name] == "group":
                    levels[name] = self._group_levels(name, data[name])
                    if len(levels[name]) < 2:
                        raise SimplydataError(f'The group column "{name}" has only one group in the rows used, so it '
                                              "cannot explain anything. Leave it out of zero_part_using=.")
            X, labels, owner, parts_of = _design(data, kinds, levels, zero_terms)
            if np.linalg.matrix_rank(X) < X.shape[1]:
                raise SimplydataError(self._rank_problem(X, labels))
            model["zero_model"] = dict(X=X, labels=labels, owner=owner, parts_of=parts_of, levels=levels,
                                       variables=zero_variables, kinds=kinds)
            model["zero_pieces"] = zero_pieces
        return explain_more(self, step, column, outcome, pieces, model)

    def _explain_family(self, outcome, column, using, link, spread_power, time, zero_part_using, interval=95,
                        robust_errors=False):
        """The GLM families and count models of statsmodels batch 4 (table/models_families.py). interval= and
        robust_errors= (coordinator's decision 2026-12-03): statsmodels conf_int(alpha=) and fit(cov_type=), "HC0"
        (True) or "cluster" (a column), the sandwiches statsmodels has for these maximum-likelihood models."""
        from .models_families import LONG_TAIL, TWEEDIE, read_link, read_power
        from .stat_tests import _interval_level

        step = "explain"
        self._need_statsmodels()
        options = {"link": read_link(outcome, link) if outcome in (TWEEDIE, LONG_TAIL) else None,
                   "power": read_power(outcome, spread_power), "spread": spread_power, "time": time,
                   "level": _interval_level(step, interval, f'table.explain("{column}", using=..., outcome="{outcome}", '
                                                            "interval=90)")}
        cluster = self._family_robust(outcome, robust_errors, options)
        extra = [("robust_errors=", cluster)] if cluster is not None else []
        if zero_part_using is not None:
            zero_terms, _ = _read_using(step, zero_part_using, self._columns)
            extra = [("zero_part_using=", name) for name in dict.fromkeys(n for term in zero_terms for n in term)]
        terms, pieces, variables, raw, missing, kinds = self._model_parts(step, column, using, outcome, None,
                                                                          "leave out", time=time, extra=extra)
        names = [column] + variables + ([time] if time is not None else [])
        names += [v for _, v in extra if v not in names]
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        _skipped_note(int((~keep).sum()), names)
        if cluster is not None:
            _labels_apart(cluster, raw[cluster][keep].tolist())
            groups = raw[cluster][keep].astype(str)
            codes = np.unique(groups, return_inverse=True)[1]
            if len(set(codes.tolist())) < 2:
                raise SimplydataError(f'robust_errors="{cluster}" needs at least 2 groups in "{cluster}"; the rows used '
                                      f"have {len(set(codes.tolist()))}.")
            options["robust"].update(codes=codes, groups=len(set(codes.tolist())))
        if time is not None:
            if kinds[time] != "number":
                raise SimplydataError(f'time= needs "{time}" to hold numbers (the time each row was followed).')
            options["exposure"] = raw[time][keep].astype(float)
            if np.any(options["exposure"] <= 0):
                raise SimplydataError(f'time= needs times above 0 in "{time}"; '
                                      f"{int((options['exposure'] <= 0).sum())} are 0 or below.")
        return self._explain_more(step, column, outcome, terms, pieces, variables, raw, kinds, keep, None,
                                  {"zero_part_using": zero_part_using, "family": options})

    def _family_robust(self, outcome, robust_errors, options):
        """robust_errors= on the batch 4 models: True or "HC0" is statsmodels cov_type="HC0", a column cov_type=
        "cluster" (gives back that column, whose empty cells then leave the rows out). statsmodels has no other
        sandwich for these maximum-likelihood models, so the rest stop and say so."""
        options["robust"] = None
        if robust_errors is False or robust_errors is None:
            return None
        names = {"positive numbers or zero": "GLM (Tweedie)", "positive numbers with a long tail": "GLM "
                 "(InverseGaussian)", "counts with any spread": "GeneralizedPoisson", "counts above zero":
                 "TruncatedLFPoisson", "counts above zero that vary a lot": "TruncatedLFNegativeBinomialP",
                 "counts with many zeros and any spread": "ZeroInflatedGeneralizedPoisson"}
        parent = names.get(outcome, "NegativeBinomialP")
        example = f'robust_errors=True (cov_type="HC0") or a column such as robust_errors="school" (cov_type="cluster")'
        if robust_errors is True or (isinstance(robust_errors, str) and robust_errors.strip().upper() == "HC0"):
            options["robust"] = {"kind": "HC0"}
            return None
        if isinstance(robust_errors, str) and robust_errors.strip().upper() in ROBUST_KINDS:
            raise SimplydataError(f'robust_errors="{robust_errors}": statsmodels {parent} has only the HC0 sandwich '
                                  "(asked for HC1, HC2 or HC3 it gives the HC0 numbers), so simplydata gives HC0: "
                                  f"{example}.")
        if isinstance(robust_errors, str) and robust_errors in self._columns:
            options["robust"] = {"kind": "cluster", "column": robust_errors}
            return robust_errors
        if isinstance(robust_errors, (list, tuple)) or (isinstance(robust_errors, str)
                                                         and robust_errors.strip().lower() in IN_TIME_ORDER):
            raise SimplydataError(f"robust_errors={robust_errors!r} (Newey-West, or two kinds at once) is the least-squares "
                                  f'sandwich of outcome="numbers" (statsmodels OLS); for statsmodels {parent} '
                                  f"simplydata gives the sandwiches statsmodels fits it with: {example}.")
        self._robust_how(robust_errors)  # the usual message for anything else
        raise SimplydataError(f"robust_errors= is {example}; not {robust_errors!r}.")

    def _more_model(self, step, column, outcome, terms, variables, raw, kinds, keep, in_order):
        """The rows and model matrix of an ordered-groups, groups, shares or many-zeros model (not fitted)."""
        from .models_more import outcome_codes

        n = int(keep.sum())
        if n == 0:
            raise SimplydataError(f"{step}() found no rows with a value in every column it needs.")
        y, groups = outcome_codes(column, outcome, raw[column][keep], kinds[column], in_order)
        data = {name: raw[name][keep] for name in variables}
        levels = {}
        for name in variables:
            if kinds[name] == "group":
                found = self._group_levels(name, data[name])
                if len(found) < 2:
                    raise SimplydataError(f'The group column "{name}" has only one group in the rows used, so it '
                                          "cannot explain anything. Leave it out of using=.")
                levels[name] = found
        X, labels, owner, parts_of = _design(data, kinds, levels, terms)
        if n <= X.shape[1]:
            raise SimplydataError(f"{step}() needs more rows ({n}) than values to estimate ({X.shape[1]}).")
        if np.linalg.matrix_rank(X) < X.shape[1]:
            raise SimplydataError(self._rank_problem(X, labels))
        kind = {"ordered groups": "ordered", "groups": "multinom", "shares": "shares"}.get(outcome, "zeros")
        return dict(kind=kind, X=X, y=y, n=n, labels=labels, owner=owner, parts_of=parts_of, levels=levels,
                    kinds=kinds, variables=variables, groups_of_outcome=groups, terms=terms, column=column,
                    outcome=outcome, keep=keep, data=data, groups=None, yes_words=None)

    # ------------------------------------------------------------------ multiple imputation
    def _explain_imputed(self, step, column, outcome, terms, pieces, variables, raw, missing, kinds, seed):
        from scipy import stats

        self._need_statsmodels()

        from .imputation_more import can_be_filled, filling, mice_data
        from .models_more import endless_note

        names = [column] + variables
        size = len(raw[column])
        text_cols = [nm for nm in names if kinds[nm] == "group" and nm != column]
        number_cols = [nm for nm in names if kinds[nm] == "number"]
        text_gap = np.any([missing[nm] for nm in text_cols], axis=0) if text_cols else np.zeros(size, dtype=bool)
        filled_cols = list(dict.fromkeys(number_cols + [column]))
        every_gap = np.all([missing[nm] for nm in filled_cols], axis=0)
        keep = ~text_gap & ~every_gap
        if text_gap.any():
            print(f"Note: {int(text_gap.sum())} rows with an empty cell in a text column "
                  f"({_list_words(_quoted(g) for g in text_cols)}) were left out: multiple imputation here fills in "
                  "number columns (and a yes/no outcome) only.")
        if every_gap.any():
            _skipped_note(int((every_gap & ~text_gap).sum()), filled_cols)
        gaps = np.any([missing[nm][keep] for nm in filled_cols], axis=0)
        rows_with_gaps = int(gaps.sum())
        if rows_with_gaps == 0:
            print("There are no empty cells to fill in, so this is the ordinary fit.")
            model = self._fit_model(step, column, outcome, None, terms, variables, raw, kinds, keep)
            coef, tests = self._report(model, pieces, None)
            return self._term_table(model, coef, tests)
        work = {nm: raw[nm][keep] for nm in names}
        yes_words = None
        if outcome == "yes or no":  # filled in as 0 and 1
            given = ~missing[column][keep]
            mapped, yes_words = self._outcome_values(column, outcome, work[column][given], kinds[column])
            yes_value = work[column][given][int(np.argmax(mapped))]
            outcome_numbers = np.array([math.nan if _missing(v) else float(v == yes_value) for v in work[column]])
        else:
            outcome_numbers = work[column].astype(float)
        can_be_filled({nm: outcome_numbers if nm == column else work[nm] for nm in filled_cols})
        frame, safe = {}, {}
        for i, nm in enumerate(names):
            key = f"v{i}"
            if nm == column or kinds[nm] == "number":
                frame[key] = outcome_numbers if nm == column else work[nm].astype(float)
                safe[nm] = key
            else:
                levels = sorted(set(work[nm].tolist()), key=_sort_key)
                for j, level in enumerate(levels[1:]):
                    frame[f"{key}_{j}"] = np.array([v == level for v in work[nm]], dtype=float)
        from .._r import need_r

        # Pooling needs R (mice), so R is started before the filling-in: a missing R is said before 20 fits, not
        # after. The filling-in sorts tied predictions stably (mice_data), so the same seed gives the same tables on
        # every computer.
        need_r(("mice",), "Pooling the filled-in tables (R mice::pool())",
               "statsmodels MICE pools with Rubin's rules but without the Barnard-Rubin degrees of freedom, "
               "so its p-values differ")
        imputer = mice_data(frame, seed)
        filled = []
        with warnings.catch_warnings(), filling():
            warnings.simplefilter("ignore")
            imputer.update_all(BURN_IN)
            for _ in range(IMPUTATIONS):
                imputer.update_all(BETWEEN)
                filled.append(imputer.data.copy())
        fit_kinds = dict(kinds)
        fit_kinds[column] = "number" if outcome != "yes or no" else "group"
        estimates, variances, model = [], [], None
        every_row = np.ones(len(filled[0]), dtype=bool)
        for data in filled:
            filled_raw = dict(work)
            for nm, key in safe.items():
                filled_raw[nm] = data[key].to_numpy(dtype=float)
            if outcome == "yes or no":
                filled_raw[column] = np.where(filled_raw[column] > 0.5, "yes", "no").astype(object)
            model = _quiet(self._fit_model, step, column, outcome, None, terms, variables, filled_raw, fit_kinds,
                           every_row)
            estimates.append(model["fit"]["beta"])
            variances.append(np.diag(model["fit"]["cov"]))
        m = IMPUTATIONS
        from .._r import r_call

        # Rubin's rules with Barnard-Rubin degrees of freedom: R mice::pool.scalar() for each coefficient
        pooled = r_call("res <- lapply(seq_len(ncol(q)), function(j) mice::pool.scalar(q[, j], u[, j], n = n, k = k)); "
                        "list(qbar = sapply(res, `[[`, 'qbar'), t = sapply(res, `[[`, 't'), "
                        "df = sapply(res, `[[`, 'df'), "
                        "lambda = sapply(res, function(r) (1 + 1 / r$m) * r$b / r$t))",
                        packages=("mice",), source="mice::pool",
                        what="Pooling the filled-in tables (R mice::pool())",
                        python_note="statsmodels MICE pools with Rubin's rules but without the Barnard-Rubin "
                                    "degrees of freedom, so its p-values differ",
                        q=np.array(estimates), u=np.array(variances), n=float(model["n"]),
                        k=float(model["X"].shape[1]))
        qbar, se = np.asarray(pooled["qbar"], dtype=float), np.sqrt(np.asarray(pooled["t"], dtype=float))
        df, lam = np.asarray(pooled["df"], dtype=float), np.asarray(pooled["lambda"], dtype=float)
        stat = qbar / se
        p = 2 * stats.t.sf(np.abs(stat), df)
        tq = stats.t.ppf(0.975, df)
        coef = dict(beta=qbar, se=se, stat=stat, p=p, low=qbar - tq * se, high=qbar + tq * se, name="t", df=df)
        self._print_terms(model, coef, f"{model['n']} rows, {rows_with_gaps} of them with empty cells filled in")
        note = None if outcome in ("numbers", "positive numbers") else endless_note(
            model, qbar, se, "the odds ratio" if outcome == "yes or no" else "the rate ratio")
        if note:
            print(note)
        formula = f"{_r_name(column)} ~ " + " + ".join(_r_pieces(pieces, model.get("levels")))
        call = {"numbers": f"lm({formula})", "yes or no": f"glm({formula}, family = binomial)",
                "counts": f"glm({formula}, family = poisson)",
                "counts (overdispersed)": f"glm({formula}, family = quasipoisson)",
                "counts that vary a lot": f"MASS::glm.nb({formula})",
                "positive numbers": f'glm({formula}, family = Gamma(link = "log"))'}[outcome]
        if yes_words:
            print(f"Outcome {yes_words}.")
        print(f"Method: multiple imputation by chained equations (predictive mean matching with {PMM_DONORS} donors, "
              f"with_seed={seed}): the empty cells were filled in {m} times, the model was fitted to each of the {m} "
              "filled-in tables, and the results were pooled with Rubin's rules (t-based intervals with Barnard-Rubin "
              f"degrees of freedom), as R pool(with(mice(...), {call})).")
        print(f"The filling-in adds uncertainty: up to {round(float(np.max(lam)) * 100)} % of the variance of an "
              "effect comes from the differences between the filled-in tables. Tests for whole group columns, R "
              "squared, AIC and BIC are not pooled here.")
        self._closing(p[1:])
        return self._term_table(model, coef, [], extra={"share of variance from empty cells": lam})

    # ------------------------------------------------------------------ add_predicted_column
    @friendly(renamed={"for_each": "for_each_group_in"})
    def add_predicted_column(self: _Same, column=None, using=None, outcome="numbers", name=None, grouped_by=None,
                             start=None, between=None, weights=None, for_each_group_in=None, interval=None, for_new_rows=False,
                             show=None, effects="for the average group") -> _Same:
        """Add a column with the value the model predicts for each row.

        table = sdata.get_example("school")
        table.add_predicted_column("marks", using=["hours", "breakfast"])
        The same model as explain() with the same options: outcome="numbers" gives the fitted
        value (R fitted(lm(...))), outcome="yes or no" the chance of yes from 0 to 1 and
        outcome="counts" the expected count (R fitted(glm(...))). With grouped_by= the
        prediction includes each group's own level (R fitted(lmer(...))); with grouped_by= and
        effects="for the whole population" (GEE, as explain()) it is the average for the whole
        population, without group levels (statsmodels GEE fittedvalues, within_groups="alike", as R
        fitted(geepack::geeglm(corstr = "exchangeable"))). Rows with an empty
        cell in a column used stay empty. Undo with table.undo().
        interval=95 adds two more columns, "predicted marks 95 % CI low" and "... high", the ends
        of the 95 % confidence interval of the predicted average (R predict(interval = "confidence"); for yes/no and counts the
        interval on the link scale, turned back, as R predict(se.fit = TRUE)). for_new_rows=True
        gives instead the wider prediction interval, where one new row would fall ("predicted
        marks 95 % prediction low" and "... high") (R
        predict(interval = "prediction"); outcome="numbers" only). From statsmodels
        get_prediction().

        A formula with one = sign is fitted as table.fit_formula() (with its options start=,
        between=, weights= and for_each_group_in=) and its value is added for every row, also rows
        whose left-hand column is empty (as R predict(nls(...), newdata)):
        table = sdata.get_example("growth")
        table.add_predicted_column("population = a * exp(b * (year - 2000))", for_each_group_in="country")
        using= a fit_formula() result takes its values instead of fitting again.
        using= an explain() result predicts from that model for the rows of this table, new rows included, without
        fitting again (statsmodels res.predict(new) and get_prediction(new).summary_frame(), R predict(m, newdata));
        interval= and for_new_rows= work as above:
          table = sdata.get_example("school")
          result = table.explain("marks", using=["hours"])
          new = sdata.table({"hours": [2, 6, 10]})
          new.add_predicted_column("marks", using=result)
        show="residuals" adds what is left over after the prediction instead, "residual of marks": the value minus
        the predicted value (statsmodels res.resid, R residuals(m, type = "response")); "left over" means the same:
          table.add_predicted_column("marks", using=["hours"], show="residuals")
        """
        step = "add_predicted_column"
        if show is not None:
            show = self._prediction_show(show)
        if getattr(using, "_explained", None) is not None:
            if show is not None:
                raise SimplydataError('show="residuals" needs the values of the column itself; with using= an explain() '
                                      "result, give the columns instead: table.add_predicted_column(\"marks\", "
                                      'using=["hours"], show="residuals").')
            return self._predict_from_result(column, using, name, interval, for_new_rows, outcome, grouped_by,
                                             start, between, weights, for_each_group_in, effects)
        if hasattr(using, "_frame") and isinstance(column, str) and "=" not in column:
            raise SimplydataError("using= takes the columns of the model, a fit_formula() result, or an explain() "
                                  "result of a model with one kind of fit (least squares or a generalised linear "
                                  "model, no grouped_by=, curves or imputation); this result holds no such model.")
        if isinstance(column, str) and "=" in column:
            if show is not None:
                raise SimplydataError('show="residuals" is for a model from explain(); for a formula, '
                                      "table.fit_formula() gives the residuals.")
            if interval is not None or for_new_rows:
                raise SimplydataError("interval= and for_new_rows= are for a model from explain(); for a formula, "
                                      "table.fit_formula() prints the uncertainty of its values.")
            if outcome != "numbers" or grouped_by is not None or _other_effects(effects):
                raise SimplydataError("outcome=, grouped_by= and effects= are for a model from explain(); a formula is "
                                      "fitted by nonlinear least squares, as table.fit_formula().")
            return self._add_formula_column(column, using, name, start, between, weights, for_each_group_in)
        given = [k for k, v in (("start", start), ("between", between), ("weights", weights),
                                ("for_each", for_each_group_in)) if v is not None]
        if given:
            raise SimplydataError(
                f"{', '.join(k + '=' for k in given)} {'is' if len(given) == 1 else 'are'} for a formula, such as "
                'table.add_predicted_column("population = a * exp(b * (year - 2000))", for_each_group_in="country").\n'
                'For a model from explain() use using= and grouped_by=, for example '
                'table.add_predicted_column("marks", using=["hours", "breakfast"]).'
            )
        if outcome not in KINDS or outcome in EXPLAIN_ONLY:
            raise SimplydataError(f'add_predicted_column() fits outcome="numbers", "yes or no", the count outcomes and '
                                  f'"positive numbers", not "{outcome}"; table.explain() fits that one.')
        terms, pieces, variables, raw, missing, kinds = self._model_parts(
            step, column, using, outcome, grouped_by, "leave out")
        names = [column] + variables + ([grouped_by] if grouped_by is not None else [])
        if name is None:
            name = f"residual of {column}" if show == "residuals" else f"predicted {column}"
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(f'{step}() needs the new column\'s name in quotes, for example name="predicted".')
        replaced = [name] if name in self._columns else []  # run again: replaced, as pandas df[name] = ... (chain sweep)
        if name in names:
            raise SimplydataValueError(f'There is already a column called "{name}", and the model reads it. Choose another '
                                       "name with name=.")
        if show == "residuals":
            if interval is not None or for_new_rows:
                raise SimplydataError('show="residuals" adds what is left over in each row; interval= and '
                                      "for_new_rows= are for the predicted values. Leave them out.")
            if name == f"predicted {column}":
                name = f"residual of {column}"
        # effects= as on explain() (follow-ups 2026-12-03): the mixed model, or GEE for the whole population
        grouping = self._check_grouping(step, outcome, grouped_by, None, "wald", effects, "alike", variables, kinds,
                                        column=column) or None
        level = self._interval_level(interval, for_new_rows, outcome, grouped_by)
        # "predicted marks 95 % CI low", or "... 95 % prediction low" for one new row: the house pattern "<thing> 95 % CI low"
        kind = "prediction" if for_new_rows else "CI"
        ends = [f"{name} {level * 100:g} % {kind} {end}" for end in ("low", "high")] if level else []
        replaced += [end for end in ends if end in self._columns]
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        model = self._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep, grouping=grouping)
        columns = [model["fit"]["fitted"]]
        if show == "residuals":  # what is left over: the value minus the fitted value (statsmodels res.resid)
            observed = np.asarray(model["y"], dtype=float)
            if model.get("fit", {}).get("trials") is not None:  # yes out of tries: on the scale of the shares
                observed = observed / np.asarray(model["fit"]["trials"], dtype=float)
            columns = [observed - np.asarray(model["fit"]["fitted"], dtype=float)]
        if level:
            columns += self._prediction_ends(model, level, for_new_rows)
        base = nw.maybe_reset_index(self._frame)
        new = []
        for label, found in zip([name] + ends, columns):
            values = [None] * len(keep)
            for i, v in zip(np.flatnonzero(keep), found):
                values[i] = float(v)
            new.append(nw.new_series(label, values, nw.Float64, backend=base.implementation))
        what = {"numbers": "the fitted value", "yes or no": "the chance of yes (0 to 1)",
                "counts": "the expected count", "counts (overdispersed)": "the expected count",
                "counts that vary a lot": "the expected count", "positive numbers": "the expected value"}[outcome]
        how = {"lm": "least squares", "binomial": "logistic regression", "poisson": "Poisson regression",
               "quasipoisson": "quasi-Poisson regression", "mixed": "linear mixed model",
               "negbin": "negative binomial regression", "gamma": "Gamma regression",
               "glmm": "generalised linear mixed model",
               "gee": "GEE, effects for the whole population (statsmodels GEE, as R geepack::geeglm())"}[model["kind"]]
        empty = len(keep) - model["n"]
        yes = f"; {model['yes_words']}" if model["yes_words"] else ""
        if show == "residuals":
            what = (f"what is left over after the prediction (the value minus {what}; statsmodels res.resid, R "
                    'residuals(type = "response"))')
        print(f'Added "{name}": {what} of "{column}" from {_list_words(_quoted(v) for v in variables)} '
              f"({how}, {model['n']} rows{yes})." + (f" {empty} rows with an empty cell stay empty." if empty else "")
              + (f" This replaced the column{'s' * (len(replaced) > 1)} {', '.join(chr(34) + c + chr(34) for c in replaced)}."
                 if replaced else ""))
        if level:
            percent = f"{level * 100:g} %"
            if for_new_rows:
                print(f'Added "{ends[0]}" and "{ends[1]}": the {percent} prediction interval, where one new row with '
                      'these values would fall (wider than the interval of the average, as R predict(interval = '
                      '"prediction"); statsmodels get_prediction()).')
            else:
                extra = "" if outcome == "numbers" else (" (worked out on the link scale and turned back, so it stays "
                                                         "within the possible values)")
                print(f'Added "{ends[0]}" and "{ends[1]}": the {percent} confidence interval of the predicted average'
                      f'{extra}, as R predict(interval = "confidence") (statsmodels get_prediction()). One new row '
                      "varies more: for_new_rows=True gives the prediction interval.")
        return self._change(f'add predicted column "{name}" ({column} from {", ".join(pieces)}, {outcome})',
                            base.with_columns(*new))

    @staticmethod
    def _prediction_show(show):
        """show= of add_predicted_column: "residuals" (missing-pieces names, D4), "left over" its everyday name."""
        plain = " ".join(show.strip().lower().split()) if isinstance(show, str) else show
        if plain in ("residuals", "residual", "left over"):
            return "residuals"
        raise SimplydataError(f'show= in add_predicted_column() is "residuals" (what is left over after the '
                              f'prediction; "left over" means the same), not {show!r}. Leave it out for the predicted '
                              "values.")

    def _predict_from_result(self, column, result, name, interval, for_new_rows, outcome, grouped_by, start, between,
                             weights, for_each_group_in, effects=EFFECTS[0]):
        """add_predicted_column(using=<explain result>): the model of that result, on the rows of this table
        (statsmodels res.predict(new) and get_prediction(new), R predict(m, newdata))."""
        step = "add_predicted_column"
        model = result._explained
        given = [k for k, v in (("outcome", outcome != "numbers"), ("grouped_by", grouped_by is not None),
                                ("start", start is not None), ("between", between is not None),
                                ("weights", weights is not None), ("for_each_group_in", for_each_group_in is not None),
                                ("effects", _other_effects(effects))) if v]
        if given:
            raise SimplydataError(f"using= an explain() result takes the model as it was fitted, so "
                                  f"{', '.join(k + '=' for k in given)} cannot change it here.")
        if column is not None and column != model["column"]:
            raise SimplydataError(f'This explain() result explains "{model["column"]}", not "{column}": write '
                                  f'table.add_predicted_column("{model["column"]}", using=result).')
        column = model["column"]
        if model["kind"] not in ("lm", "binomial", "poisson", "negbin", "gamma") or model.get("splines") \
                or model.get("time") is not None or model.get("out_of") is not None \
                or model.get("weights") is not None or (model.get("fit") or {}).get("robust"):
            raise SimplydataError("using= an explain() result predicts from a model fitted by least squares or a "
                                  "generalised linear model without grouped_by=, with_knots=, time=, out_of=, "
                                  "weights= or robust_errors=; for "
                                  "this one give the columns again: table.add_predicted_column(\"marks\", "
                                  'using=["hours"]).')
        variables, kinds, levels = model["variables"], model["kinds"], model["levels"]
        missing_columns = [v for v in variables if v not in self._columns]
        if missing_columns:
            raise SimplydataError(f"The model reads {_list_words(_quoted(v) for v in missing_columns)}, which "
                                  f"{'is' if len(missing_columns) == 1 else 'are'} not in this table.")
        frame = self._frame
        keep = np.ones(len(frame), dtype=bool)
        data = {}
        for v in variables:
            if kinds[v] == "number":
                if not frame.schema[v].is_numeric():
                    raise SimplydataError(f'The model read "{v}" as numbers, but here it holds text.')
                values = frame[v].cast(nw.Float64).to_numpy().astype(float)
                keep &= ~np.isnan(values)
            else:
                values = np.array(frame[v].to_list(), dtype=object)
                keep &= np.array([not _missing(x) for x in values], dtype=bool)
                unseen = sorted({_label(x) for x, k in zip(values, keep) if k} - {_label(x) for x in levels[v]})
                if unseen:
                    raise SimplydataError(f'"{v}" has {_list_words(_quoted(u) for u in unseen[:5])} here, which the '
                                          "model never saw, so it has no effect for "
                                          f"{'it' if len(unseen) == 1 else 'them'} (statsmodels and R stop too).")
            data[v] = values
        kept = {v: data[v][keep] for v in variables}
        X, labels, _, _ = _design(kept, kinds, levels, model["terms"])
        if labels != list(model["labels"]):  # pragma: no cover - the same terms and levels give the same columns
            raise SimplydataError("The new rows do not make the model's columns.")
        level = self._interval_level(interval, for_new_rows, model["outcome"], None)
        if name is None:
            name = f"predicted {column}"
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(f'{step}() needs the new column\'s name in quotes, for example name="predicted".')
        fitted = self._statsmodels_fit(model)
        frame_new = fitted.get_prediction(X).summary_frame(alpha=1 - (level or 0.95))
        columns = [np.asarray(frame_new["mean"], dtype=float)]
        kind_word = "prediction" if for_new_rows else "CI"
        ends = [f"{name} {level * 100:g} % {kind_word} {end}" for end in ("low", "high")] if level else []
        if level:
            which = "obs" if for_new_rows else "mean"
            columns += [np.asarray(frame_new[f"{which}_ci_lower"]), np.asarray(frame_new[f"{which}_ci_upper"])]
        replaced = [c for c in [name] + ends if c in self._columns]
        base = nw.maybe_reset_index(frame)
        new = []
        for label, found in zip([name] + ends, columns):
            values = [None] * len(keep)
            for i, value in zip(np.flatnonzero(keep), found):
                values[i] = float(value)
            new.append(nw.new_series(label, values, nw.Float64, backend=base.implementation))
        empty = int((~keep).sum())
        print(f'Added "{name}": the value of "{column}" the explain() model predicts for each of these '
              f"{int(keep.sum())} rows, from {_list_words(_quoted(v) for v in variables)} (the model fitted on "
              f"{model['n']} rows, not fitted again; statsmodels res.predict(new), R predict(m, newdata))."
              + (f" {empty} rows with an empty cell stay empty." if empty else "")
              + (f" This replaced the column{'s' * (len(replaced) > 1)} {', '.join(chr(34) + c + chr(34) for c in replaced)}."
                 if replaced else ""))
        if level:
            print(f'Added "{ends[0]}" and "{ends[1]}": the {level * 100:g} % '
                  + ("prediction interval, where one new row would fall" if for_new_rows else
                     "confidence interval of the predicted average")
                  + " (statsmodels get_prediction().summary_frame()).")
        return self._change(f'add predicted column "{name}" (from an explain() result)', base.with_columns(*new))

    @staticmethod
    def _interval_level(interval, for_new_rows, outcome, grouped_by):
        """interval=95 (or 0.95) as a share; None for no interval."""
        if not isinstance(for_new_rows, bool):
            raise SimplydataError(f"for_new_rows= is True or False, not {for_new_rows!r}.")
        if interval is None and not for_new_rows:
            return None
        if interval is None:
            interval = 95
        if isinstance(interval, bool) or not isinstance(interval, (int, float)) or not (0 < interval < 100):
            raise SimplydataError(f"interval= is the level in percent, for example interval=95, not {interval!r}.")
        level = interval / 100 if interval >= 1 else float(interval)
        if grouped_by is not None:
            raise SimplydataError("interval= and for_new_rows= work on models without grouped_by=; R predict() gives "
                                  "no intervals for mixed models either.")
        if outcome not in ("numbers", "yes or no", "counts", "counts (overdispersed)", "counts that vary a lot",
                           "positive numbers"):
            raise SimplydataError(f'interval= works with outcome="numbers", "yes or no", the count outcomes and '
                                  f'"positive numbers", not "{outcome}".')
        if for_new_rows and outcome != "numbers":
            raise SimplydataError('for_new_rows=True (a prediction interval for one new row) is for outcome="numbers"; '
                                  "for yes/no and counts a single row is 0/1 or a whole number, and R gives no such "
                                  "interval. Use interval=95 for the interval of the predicted average.")
        return level

    def _prediction_ends(self, model, level, for_new_rows):
        """Low and high ends from statsmodels get_prediction(): the mean's interval or (least squares) the
        observation's, as R predict(interval = "confidence" / "prediction")."""
        frame = self._statsmodels_fit(model).get_prediction(model["X"]).summary_frame(alpha=1 - level)
        which = "obs" if for_new_rows else "mean"
        return [np.asarray(frame[f"{which}_ci_lower"]), np.asarray(frame[f"{which}_ci_upper"])]


def _time_robust_lines(kind, columns, groups, lag, df=None, gaps=0, shortest=None):
    """What explain() prints for robust_errors="in time order" and the lists (statsmodels batch 2, 2.8 and 2.9).
    df: the degrees of freedom of the two-way cluster t-tests (statsmodels'); gaps: the rows left out (empty cells)
    that sat between rows used, which the time-order errors take as next-door rows; shortest: the fewest rows of a
    group, for the panel form."""
    rows, rule = lag if lag else (None, False)
    said = (f"{rows} rows back (rows_back= not given: Newey and West's rule floor(4 (n / 100) ^ (2 / 9)), "
            "the rule statsmodels uses in S_hac_simple)" if rule else f"{rows} rows back (rows_back={rows})")
    same = ("t-tests and 95 % intervals with the residual degrees of freedom, as R lmtest::coeftest(). The effects "
            "themselves do not change.")
    gap_note = ([f"Note: {gaps} {'row' if gaps == 1 else 'rows'} left out for empty cells sat between rows that are "
                 f"used, so the rows on either side of each gap count as next-door rows here. Fill the empty cells "
                 "first if the time between rows matters."] if gaps else [])
    if kind == "HAC":
        return [f"Instead of the usual standard errors: errors that allow rows near each other in table order to be "
                f"alike, up to {said} (Newey-West, statsmodels OLS(cov_type=\"HAC\"), as R sandwich::NeweyWest(m, "
                f"lag = {rows}, prewhite = FALSE, adjust = FALSE) with lmtest::coeftest()): {same}",
                "The rows are taken in table order: sort the table by time first if it is not."] + gap_note
    if kind == "two-way":
        a, b = columns
        df = round(df)
        return [f'Instead of the usual standard errors: errors that allow rows of the same "{a}" ({groups[0]} groups) '
                f'and rows of the same "{b}" ({groups[1]} groups) to be alike (two-way clusters, statsmodels '
                f'OLS(cov_type="cluster", use_t=True) with both columns, as R sandwich::vcovCL(m, cluster = ~{a} + '
                f"{b})): t-tests and 95 % intervals with {df} degrees of freedom (the smaller number of groups - 1), "
                "as statsmodels gives them. The effects themselves do not change."] + _few_groups(columns, groups)
    return [f'Instead of the usual standard errors: errors that allow rows of the same "{columns[0]}" '
            f"({groups[0]} groups) near each other in table order to be alike, up to {said} (Newey-West within each "
            f'group, statsmodels OLS(cov_type="hac-panel")): {same}',
            f"These errors rest on long runs of rows within each group, not on many groups; the shortest group here "
            f"has {shortest} rows."] + gap_note


def _few_groups(columns, groups):
    """The note of robust_errors="school" for few groups, for each column of a list on robust_errors=."""
    return [f'Note: only {count} groups in "{name}"; cluster-robust errors need many groups (20 to 50 or more) and '
            "can be too small with fewer." for name, count in zip(columns, groups) if count < 20]


def _rows_between(keep, groups=None):
    """How many rows left out (keep False) sit between two rows used, in table order: the time-order errors take the
    rows on either side as next-door rows. With groups (the panel form), only gaps inside one group count."""
    used = np.flatnonzero(keep)
    count = 0
    for a, b in zip(used[:-1], used[1:]):
        if b - a > 1 and (groups is None or groups[a] == groups[b]):
            count += int(b - a - 1)
    return count


def _least_squares_model(model):
    """The statsmodels model of a least-squares fit for its robust errors: OLS, or WLS with the precision weights
    of weights= (R lm(weights =), whose sandwich errors statsmodels WLS(...).fit(cov_type=) gives)."""
    from statsmodels.regression.linear_model import OLS, WLS

    weights = model["fit"].get("weights")
    if weights is None:
        return OLS(model["y"], model["X"])
    return WLS(model["y"], model["X"], weights=np.asarray(weights, dtype=float))


def _ls_name(fit):
    """OLS, or WLS when weights= was given: the statsmodels model the robust errors came from."""
    return "OLS" if fit.get("weights") is None else "WLS"
