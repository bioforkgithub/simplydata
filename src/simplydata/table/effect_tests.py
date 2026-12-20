"""explain(..., test_whether="hours = sleep"): tests of linear hypotheses after a model (book gaps, batch E2, O21).

One equation, or a list tested together, in the names of the "term" column of explain()'s result. simplydata
only swaps each term name for the model's own column name (plumbing); statsmodels reads the equations and runs
the test: f_test() for least squares (an F test) and wald_test(scalar=True) for the generalised linear models (a
Wald chi-square test), as R car::linearHypothesis(). With robust_errors= the test uses the robust covariance of
the model, as linearHypothesis(m, vcov. = ).
"""

from __future__ import annotations

import math
import re
import warnings

from .._errors import SimplydataError
from .stat_tests import _list_words, _num, _whole
from .summaries import _p_sentence

# the kinds of model explain() fits by least squares or as a GLM (statsmodels OLS / WLS / GLM)
TESTABLE_KINDS = ("lm", "binomial", "poisson", "quasipoisson", "negbin", "gamma", "quasibinomial")
WHAT_RUNS = "tests of effects (test_whether=) are for least-squares and generalised linear models here"
EXAMPLE = 'table.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep")'
_NUMBER = re.compile(r"(?<![\w.])(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?(?![\w.])")
SCALE = {"binomial": ("the log-odds scale (the log of the odds ratios above)", "an odds ratio of 1"),
         "quasibinomial": ("the log-odds scale (the log of the odds ratios above)", "an odds ratio of 1"),
         "poisson": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "quasipoisson": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "negbin": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "gamma": ("the log scale (the log of the ratios of averages above)", "a ratio of 1")}


def read_equations(value):
    """test_whether= as a list of equations (text), checked for its form only."""
    if isinstance(value, str):
        found = [value]
    elif isinstance(value, (list, tuple)) and value and all(isinstance(v, str) for v in value):
        found = list(value)
    else:
        raise SimplydataError('test_whether= is an equation in the names of the terms, in quotes, such as '
                              'test_whether="hours = sleep", or a list of them tested together, such as '
                              f'test_whether=["hours = 0", "sleep = 0"]; not {value!r}.\nFor example, {EXAMPLE}')
    found = [" ".join(v.split()) for v in found]
    if any(not v for v in found):
        raise SimplydataError(f"test_whether= has an empty equation; write each one with the names of the terms, such "
                              f'as "hours = sleep", "hours = 2" or "hours + sleep = 0".\nFor example, {EXAMPLE}')
    if len(set(found)) < len(found):
        raise SimplydataError("test_whether= has the same equation twice; give each one once.")
    return found


def check_options(given):
    """Before anything is fitted or printed: the options under which explain() fits no least-squares or GLM model
    (given: [(option, its value, its default)])."""
    used = [option for option, value, default in given if value is not default and value != default]
    if used:
        values = {option: value for option, value, _ in given}
        hint = ""
        if "grouped_by=" in used and isinstance(values["grouped_by="], str):
            hint = (f' For rows in groups, robust_errors="{values["grouped_by="]}" (errors that allow rows of the same '
                    "group to be alike, on the least-squares or GLM model) works with test_whether=.")
        raise SimplydataError(f"{WHAT_RUNS}, so test_whether= cannot be used with {_list_words(used)} yet.{hint}\n"
                              f"For example, {EXAMPLE}")


def check_outcome(outcome):
    from .models import KINDS

    if outcome not in KINDS:
        outcomes = _list_words(f'"{o}"' for o in KINDS)
        raise SimplydataError(f'{WHAT_RUNS}: outcome= {outcomes}, not outcome="{outcome}".\nFor example, {EXAMPLE}')


def _results(model):
    """The statsmodels results the model's effects come from, and the covariance to test with (None: its own)."""
    fit = model["fit"]
    if fit.get("robust_result") is not None:  # least squares with robust errors: statsmodels' own robust fit
        return fit["robust_result"], None
    if model["kind"] == "lm":
        from .models import _least_squares_model

        return _least_squares_model(model).fit(method="qr"), None
    return fit["result"], (fit["cov"] if fit.get("robust") else None)


def _swap_names(text, labels, names):
    """Each term name in text swapped for the model's own column name, in one pass (longest names first)."""
    order = sorted(range(len(labels)), key=lambda j: -len(labels[j]))
    pattern = re.compile("|".join(r"(?<![\w.])" + re.escape(labels[j]) + r"(?![\w.])" for j in order))
    where = {labels[j]: names[j] for j in order}
    swapped = pattern.sub(lambda m: where[m.group(0)], text)
    rest = _NUMBER.sub(" ", pattern.sub(" ", text))
    return swapped, rest


def _texts(equations):
    """The equations as written in Python: "hours = sleep", or ["hours = 0", "sleep = 0"]."""
    quoted = [f'"{e}"' for e in equations]
    return quoted[0] if len(quoted) == 1 else "[" + ", ".join(quoted) + "]"


def run_test(model, equations):
    """statsmodels f_test() or wald_test(scalar=True) of the equations; gives back what the printout and the result
    row need. Stops with advice when an equation names something that is not a term or statsmodels cannot read it."""
    from patsy import PatsyError

    if model["kind"] not in TESTABLE_KINDS:
        raise SimplydataError(f"{WHAT_RUNS}; this model is not one of them.\nFor example, {EXAMPLE}")
    labels = list(model["labels"])
    result, cov = _results(model)
    names = list(result.model.exog_names)
    if len(names) != len(labels):
        raise SimplydataError("test_whether= could not match the terms to the model's columns.")
    terms = _list_words(f'"{label}"' for label in labels)
    swapped = []
    for text in equations:
        changed, rest = _swap_names(text, labels, names)
        if re.search(r"[^\s\d+\-*/=().]", rest):
            unknown = [w.strip() for w in re.findall(r"[^\s\d+\-*/=().][^+\-*/=]*", rest) if w.strip()]
            raise SimplydataError(
                f'test_whether="{text}" names {_list_words(chr(34) + w + chr(34) for w in unknown) or "something"}, '
                f"which is not a term of this model. The terms, as in the \"term\" column of the result, are {terms}. "
                "A group column has one term for each group but the first (the column's name with the group in "
                "brackets); to test a whole group column, list one equation for each of its terms, or use "
                "table_of_tests=.")
        swapped.append(changed)
    lm = model["kind"] == "lm"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            if lm:
                found = result.f_test(swapped[0] if len(swapped) == 1 else swapped)
            else:
                found = result.wald_test(swapped[0] if len(swapped) == 1 else swapped, cov_p=cov, scalar=True,
                                         use_f=False)
        except (PatsyError, ValueError) as error:
            first = " ".join(str(error).split("\n")[0].split())
            raise SimplydataError(
                f"statsmodels could not read test_whether={_texts(equations)} "
                f"({first}). Write each equation with the term names ({terms}) and numbers, such as "
                '"hours = sleep", "hours = 2", "hours = 2 * sleep" or "hours + sleep = 0".') from None
    for warning in caught:
        if "full rank" in str(warning.message):
            raise SimplydataError(
                f"The equations of test_whether= are not {len(equations)} separate questions: one follows from the "
                "others (statsmodels: the covariance of the constraints does not have full rank), so the test would "
                "count it twice. Give each equation once, leaving out any that follows from the others.")
    if lm:
        statistic, df1, df2 = float(found.fvalue), float(found.df_num), float(found.df_denom)
    else:
        statistic, df1, df2 = float(found.statistic), float(found.df_denom), math.nan  # chi2: its df in df_denom
    return dict(equations=equations, statistic=statistic, df1=df1, df2=df2, p=float(found.pvalue), lm=lm,
                robust=bool(model["fit"].get("robust")), how=model["fit"].get("robust_how"),
                ls_name="OLS" if model["fit"].get("weights") is None else "WLS")


def report(model, found):
    """Print the test after the model; gives back the row for the result table."""
    equations = found["equations"]
    quoted = _list_words(f'"{e}"' for e in equations)
    one = len(equations) == 1
    p = found["p"]
    if found["lm"]:
        shown = f"F = {_num(found['statistic'])}, df = {_whole(found['df1'])} and {_whole(found['df2'])}"
        name = "F"
    else:
        shown = f"Wald chi-square = {_num(found['statistic'])}, df = {_whole(found['df1'])}"
        name = "chi-square"
    if math.isnan(found["statistic"]) or math.isnan(p):
        print(f"Test of {quoted}{'' if one else ' together'}: cannot be worked out here (statsmodels gives no "
              "number for it with these rows).")
    else:
        sentence = _p_sentence(p, if_none=f"{quoted} {'were' if one else 'all were'} truly so",
                               this=f"a difference from {'it' if one else 'them'} this big or bigger",
                               not_shown=f"that {quoted} {'holds' if one else 'hold'}; the data cannot tell")
        print(f"Test of {quoted}{'' if one else ' together'}: {shown}. {sentence}")
    if model.get("standardised"):
        print("The equations are about the standardised effects above (each per standard deviation).")
    elif model.get("link"):
        print(f'The equations are about the effects on the {model["link"]} scale (the estimates above).')
    elif model["kind"] in SCALE:
        scale, none = SCALE[model["kind"]]
        print(f'The equations are about the effects on {scale}, so "... = 0" means {none}.')
    call = f"f_test({_texts(equations)})" if found["lm"] else f"wald_test({_texts(equations)}, scalar=True)"
    model_name = found["ls_name"] if found["lm"] else "GLM"
    test = "an F test" if found["lm"] else "a Wald chi-square test"
    robust = ""
    vcov = ""
    if found["robust"]:
        how = found["how"] or ("HC3", None, None)
        kind = how[0]
        robust = f' with the robust errors above (cov_type="{kind}")' if found["lm"] else " with the robust errors above"
        vcov = ", vcov. = those robust errors"
        if found["lm"] and kind in ("cluster", "two-way"):
            robust += ", the second df the number of groups - 1, as statsmodels gives it"
    r_texts = f'"{equations[0]}"' if one else "c(" + ", ".join(f'"{e}"' for e in equations) + ")"
    print(f"Method: statsmodels {model_name} {call}{robust}, {test}, as R car::linearHypothesis(m, {r_texts}{vcov}).")
    row = {"term": " and ".join(equations) + " (test)", "statistic name": name, "statistic": found["statistic"],
           "degrees of freedom": found["df1"], "p-value": p}
    if found["lm"]:
        row["degrees of freedom 2"] = found["df2"]
    return row
