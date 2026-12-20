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
from collections import Counter

import numpy as np

from .._errors import SimplydataError
from .stat_tests import _list_words, _num, _whole
from .summaries import _p_sentence

# the kinds of model explain() fits by least squares or as a GLM (statsmodels OLS / WLS / GLM)
TESTABLE_KINDS = ("lm", "binomial", "poisson", "quasipoisson", "negbin", "gamma", "quasibinomial")
WHAT_RUNS = "tests of effects (test_whether=) are for least-squares and generalised linear models here"
EXAMPLE = 'table.explain("marks", using=["hours", "sleep"], test_whether="hours = sleep")'
_NUMBER = re.compile(r"(?<![\w.])(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?(?![\w.])")
_EQUALS = re.compile(r"(?<![=<>!])=(?!=)")  # one "=" sign ("==" is left to statsmodels, which refuses it)
SCALE = {"binomial": ("the log-odds scale (the log of the odds ratios above)", "an odds ratio of 1"),
         "quasibinomial": ("the log-odds scale (the log of the odds ratios above)", "an odds ratio of 1"),
         "poisson": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "quasipoisson": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "negbin": ("the log scale (the log of the rate ratios above)", "a rate ratio of 1"),
         "gamma": ("the log scale (the log of the ratios of averages above)", "a ratio of 1")}
# R's own coefficient names: a syntactic name (R make.names()), or one in backticks
_R_SYNTACTIC = re.compile(r"(?:[A-Za-z]|\.(?![0-9]))[A-Za-z0-9._]*")
_R_RESERVED = {"if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL", "Inf",
               "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in"}


def read_equations(value):
    """test_whether= as a list of equations (text), checked for its form only; an equation without "=" is read as
    "... = 0", as statsmodels and R read it."""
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
    read = []
    for text in found:
        signs = len(_EQUALS.findall(text))
        if signs > 1:
            sides = [side.strip() for side in _EQUALS.split(text)]
            pairs = [f'"{sides[i]} = {sides[i + 1]}"' for i in range(len(sides) - 1)]
            raise SimplydataError(f'test_whether="{text}" has {signs} "=" signs; write one "=" in each equation, and '
                                  f"give a list to test them together, such as test_whether=[{', '.join(pairs)}].")
        read.append(text if signs or "==" in text else f"{text} = 0")
    if len(set(read)) < len(read):
        raise SimplydataError("test_whether= has the same equation twice; give each one once.")
    return read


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


def _name_pattern(label):
    return r"(?<![\w.])" + re.escape(label) + r"(?![\w.])"


def _name_order(labels):
    """The term names to look for, longest first; a name that reads as a number is never one (a number in
    test_whether= always means the number)."""
    return sorted((j for j in range(len(labels)) if not _NUMBER.fullmatch(labels[j])), key=lambda j: -len(labels[j]))


def _swap_names(text, labels, names):
    """Each term name in text swapped for names[j], in one pass (longest names first). Gives back the swapped text,
    the text left once the names and numbers are taken out, and the term names found."""
    order = _name_order(labels)
    pattern = re.compile("|".join(_name_pattern(labels[j]) for j in order))
    where = {labels[j]: names[j] for j in reversed(order)}  # two alike names stop in _check_names
    swapped = pattern.sub(lambda m: where[m.group(0)], text)
    found = [m.group(0) for m in pattern.finditer(text)]
    rest = _NUMBER.sub(" ", pattern.sub(" ", text))
    return swapped, rest, found


def _texts(equations):
    """The equations as written in Python: "hours = sleep", or ["hours = 0", "sleep = 0"]."""
    quoted = [f'"{e}"' for e in equations]
    return quoted[0] if len(quoted) == 1 else "[" + ", ".join(quoted) + "]"


def _where_from(model, j):
    """Where a term comes from (and the column to rename), for the stop about two terms with one name."""
    parts = model["parts_of"][j]
    if len(parts) == 1 and parts[0][1] is None:
        return f'the number column "{parts[0][0]}"', parts[0][0]
    if len(parts) == 1 and isinstance(parts[0][1], tuple):
        group, level = parts[0][1]
        return f'the group "{level}" of the column "{group}"', group
    return f'the term of "{" * ".join(model["terms"][model["owner"][j]])}"', None


def _check_names(model, text, labels, found):
    """Stops for a term name that is also a number, and for two terms with one name: simplydata does not guess."""
    for label in labels:
        if _NUMBER.fullmatch(label) and re.search(_name_pattern(label), text):
            raise SimplydataError(
                f'test_whether="{text}" has "{label}", which is a number and also the name of a column of this model; '
                f"in test_whether= a number always means the number, so simplydata does not guess. Rename the column "
                f'first, for example table.rename_column("{label}", to="column {label}"), and use the new name in '
                "test_whether=.")
    counts = Counter(labels)
    for label in dict.fromkeys(found):
        if counts[label] > 1:
            sources = [_where_from(model, j) for j in range(len(labels)) if labels[j] == label]
            column = next((name for _, name in sources if name), label)
            raise SimplydataError(
                f'"{label}" is the name of {counts[label]} terms of this model: {_list_words(s for s, _ in sources)}, '
                f'so test_whether="{text}" cannot tell which one you mean. Rename a column first, for example '
                f'table.rename_column("{column}", to="{column} 2"), and use the new name in test_whether=.')


def _unknown_stop(text, rest, labels):
    terms = _list_words(f'"{label}"' for label in labels)
    if re.search(r"\(intercept\)", rest, re.IGNORECASE):
        raise SimplydataError(f'test_whether="{text}": the intercept is written "(intercept)", in small letters, as in '
                              'the "term" column of the result ("(Intercept)" is R\'s spelling), such as '
                              'test_whether="(intercept) = 30".')
    if ":" in rest:
        both = [label for label in labels if " : " in label]
        named = (f"this model's are {_list_words(chr(34) + b + chr(34) for b in both)}" if both else
                 'this model has none (an interaction comes from "a * b" in using=)')
        raise SimplydataError(f'test_whether="{text}" names an interaction in a way that is not a term of this model. '
                              'Interactions are named as in the "term" column of the result, with spaces around ":", '
                              f'such as "hours : sleep"; {named}.')
    unknown = [w.strip() for w in re.findall(r"[^\s\d+\-*/=().][^+\-*/=]*", rest) if w.strip()]
    raise SimplydataError(
        f'test_whether="{text}" names {_list_words(chr(34) + w + chr(34) for w in unknown) or "something"}, '
        f"which is not a term of this model. The terms, as in the \"term\" column of the result, are {terms}. "
        "A group column has one term for each group but the first (the column's name with the group in "
        "brackets); to test a whole group column, list one equation for each of its terms, or use "
        "table_of_tests=.")


def _rank_stop(model, equations, names, swapped):
    """statsmodels' warning that the covariance of the constraints does not have full rank, said with its true
    reason: equations that repeat or contradict each other, or robust errors from too few groups."""
    from patsy import DesignInfo

    constraint = DesignInfo(names).linear_constraint(swapped)  # the equations as statsmodels reads them
    coefs, constants = np.asarray(constraint.coefs, dtype=float), np.asarray(constraint.constants, dtype=float)
    rank = int(np.linalg.matrix_rank(coefs))
    count = len(equations)
    said = "(statsmodels: the covariance of the constraints does not have full rank)"
    if rank < count:
        if int(np.linalg.matrix_rank(np.column_stack([coefs, constants]))) > rank:
            raise SimplydataError(
                f"The {count} equations of test_whether= contradict each other: no effects can make them all true at "
                f'once (such as "hours = 0" with "hours = 1") {said}. Test them one at a time, or give equations '
                "that can all hold together.")
        raise SimplydataError(
            f"The equations of test_whether= are not {count} separate questions: one follows from the others "
            f"{said}, so the test would count it twice. Give each equation once, leaving out any that follows from "
            "the others.")
    how = model["fit"].get("robust_how") or (None, None, None)
    if how[0] == "cluster" and how[2]:
        groups = int(how[2])
        raise SimplydataError(
            f'The robust errors from the {groups} groups of "{how[1]}" can test at most {groups - 1} equations '
            f"together (cluster-robust errors from {groups} groups have only {groups - 1} separate directions), and "
            f"test_whether= has {count} {said}. Test fewer equations together, or use robust errors from a column "
            "with more groups.")
    if how[0] == "two-way" and how[2]:
        raise SimplydataError(
            f'The two-way robust errors from "{how[1][0]}" ({how[2][0]} groups) and "{how[1][1]}" ({how[2][1]} '
            f"groups) cannot test these {count} equations together: errors from so few groups have fewer separate "
            f"directions than there are equations {said}. Test fewer equations together.")
    raise SimplydataError(
        f"The {count} equations of test_whether= are separate, but the covariance of the effects cannot tell them "
        f"apart with these rows {said}. Test fewer equations together.")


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
    swapped, odd = [], []
    for text in equations:
        changed, rest, found = _swap_names(text, labels, names)
        _check_names(model, text, labels, found)
        if re.search(r"[^\s\d+\-*/=().]", rest):
            _unknown_stop(text, rest, labels)
        odd += [label for label in found if re.search(r"[+\-*/=]", label) and label not in odd]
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
    if any("full rank" in str(warning.message) for warning in caught):
        _rank_stop(model, equations, names, swapped)
    if lm:
        statistic, df1, df2 = float(found.fvalue), float(found.df_num), float(found.df_denom)
    else:
        statistic, df1, df2 = float(found.statistic), float(found.df_denom), math.nan  # chi2: its df in df_denom
    return dict(equations=equations, statistic=statistic, df1=df1, df2=df2, p=float(found.pvalue), lm=lm,
                robust=bool(model["fit"].get("robust")), how=model["fit"].get("robust_how"),
                ls_name="OLS" if model["fit"].get("weights") is None else "WLS", odd=odd,
                r_equations=_r_equations(model, equations))


# ---------------------------------------------------------------------------- the R call of the Method line
def _r_column(name):
    """A column's name as R writes it in a formula: as it is, or in backticks."""
    name = str(name)
    return name if _R_SYNTACTIC.fullmatch(name) and name not in _R_RESERVED else f"`{name}`"


def _r_level(level):
    if hasattr(level, "item"):
        level = level.item()
    if isinstance(level, bool):
        return "TRUE" if level else "FALSE"
    if isinstance(level, float) and level.is_integer():
        return str(int(level))
    return str(level)


def _r_names(model):
    """R's coefficient names of the model's columns (R model.matrix() with treatment contrasts), None where R's
    name is not sure (curve parts, or a group name R would put in backticks)."""
    from .models import CURVE, INTERCEPT

    found = []
    for j, label in enumerate(model["labels"]):
        if label == INTERCEPT:
            found.append("(Intercept)")
            continue
        pieces = []
        for part, info in model["parts_of"][j]:
            if info is None:
                pieces.append(_r_column(part))
            elif isinstance(info, tuple) and info[0] != CURVE:
                joined = f"{info[0]}{_r_level(info[1])}"
                pieces.append(joined if _R_SYNTACTIC.fullmatch(joined) else None)
            else:
                pieces.append(None)
        found.append(None if None in pieces else ":".join(pieces))
    return found


def _r_equations(model, equations):
    """The equations in R's coefficient names, in a form R car::linearHypothesis() reads (numbers times effects,
    the number first, one "=", numbers without exponents), or None when R would not read one of them."""
    labels = list(model["labels"])
    r_names = _r_names(model)
    pattern = re.compile("|".join(f"(?P<t{j}>{_name_pattern(labels[j])})" for j in _name_order(labels)))
    written = []
    for text in equations:
        tokens, at = [], 0
        for match in pattern.finditer(text):
            tokens += _r_tokens(text[at:match.start()])
            tokens.append(("name", r_names[int(match.lastgroup[1:])]))
            at = match.end()
        tokens += _r_tokens(text[at:])
        if not _r_form(tokens):
            return None
        written.append(" ".join(value for _, value in tokens))
    return written


def _r_tokens(piece):
    tokens = []
    for value in re.findall(r"\d+\.\d*|\.\d+|\d+|[+\-*=]|\S", piece):
        kind = "number" if re.fullmatch(r"\d+\.\d*|\.\d+|\d+", value) else "sign" if value in "+-*=" else "other"
        tokens.append((kind, value))
    return tokens


def _r_form(tokens):
    if any(kind == "other" or (kind == "name" and value is None) for kind, value in tokens):
        return False
    if sum(kind == "sign" and value == "=" for kind, value in tokens) != 1:
        return False
    for i, (kind, value) in enumerate(tokens):
        if kind == "sign" and value == "*":  # R reads a number times an effect, the number first
            if i == 0 or tokens[i - 1][0] != "number" or i + 1 == len(tokens) or tokens[i + 1][0] == "sign":
                return False
    return True


def _r_vcov(model, found):
    """R's own sandwich call for the robust errors used, or None when no R call is checked to give the same."""
    fit = model["fit"]
    kind, column, _ = found["how"] or ("HC3", None, None)
    if found["lm"]:
        if kind in ("HC0", "HC1", "HC2", "HC3"):
            return f'sandwich::vcovHC(m, type = "{kind}")'
        if kind == "cluster":
            return f"sandwich::vcovCL(m, cluster = ~ {_r_column(column)})"
        if kind == "two-way":
            return f"sandwich::vcovCL(m, cluster = ~ {_r_column(column[0])} + {_r_column(column[1])})"
        if kind == "HAC":
            return f"sandwich::NeweyWest(m, lag = {fit['robust_lag'][0]}, prewhite = FALSE, adjust = FALSE)"
        return None
    if fit.get("robust_statsmodels"):  # statsmodels GLM's own sandwich (the links of batch 4)
        return None
    if kind == "cluster":
        return f"sandwich::vcovCL(m, cluster = ~ {_r_column(column)})"
    return f'sandwich::vcovHC(m, type = "{kind}")'


def _sm_robust(model, found):
    """The robust errors that ran, as the Method line names them."""
    fit = model["fit"]
    kind, column, _ = found["how"] or ("HC3", None, None)
    if not found["lm"]:
        if fit.get("robust_statsmodels"):
            name = "cluster" if kind == "cluster" else "HC0"
            return f' with the robust errors above (statsmodels GLM cov_type="{name}")'
        return f" with the robust errors above (R {_r_vcov(model, found)})"
    if kind == "cluster":
        return f' with the robust errors above (cov_type="cluster", groups from "{column}")'
    if kind == "two-way":
        return (f' with the robust errors above (cov_type="cluster" with the two group columns "{column[0]}" and '
                f'"{column[1]}")')
    if kind == "HAC":
        return f' with the robust errors above (cov_type="HAC", maxlags={fit["robust_lag"][0]})'
    if kind == "hac-panel":
        return (f' with the robust errors above (cov_type="hac-panel", groups from "{column[0]}", '
                f'maxlags={fit["robust_lag"][0]})')
    return f' with the robust errors above (cov_type="{kind}")'


def _r_part(model, found):
    """The end of the Method line: R's own call when it runs in R and gives the same numbers, or what differs."""
    equations = found["r_equations"]
    texts = None
    if equations is not None:
        texts = f'"{equations[0]}"' if len(equations) == 1 else "c(" + ", ".join(f'"{e}"' for e in equations) + ")"
    vcov = _r_vcov(model, found) if found["robust"] else ""
    if vcov is None:
        return (", the same kind of test as R car::linearHypothesis(); no R sandwich call is checked to give these "
                "robust errors, so no R call is shown.")
    how = (found["how"] or (None,))[0]
    call = None if texts is None else f"car::linearHypothesis(m, {texts}{', vcov. = ' + vcov if vcov else ''})"
    if call and model.get("standardised"):
        call += " with m fitted on the z-scores of the number columns (R scale())"
    if found["lm"] and found["robust"] and how in ("cluster", "two-way"):
        which = "the smaller number of groups - 1" if how == "two-way" else "the number of groups - 1"
        r_side = f"R {call}" if call else f"R car::linearHypothesis() with vcov. = {vcov}"
        return (f". {r_side} gives the same F but compares it with {_whole(model['fit']['df'])} degrees of freedom "
                f"(the rows less the effects), so its p-value is smaller; statsmodels, used here, takes "
                f"{_whole(found['df2'])} ({which}), as explain()'s own t-tests with these errors do, which is safer "
                "with few groups.")
    if call is None:
        return (', the same test as R car::linearHypothesis(), which reads only numbers times effects (such as '
                '"hours = 0.5 * sleep", the number first and no "/"), so no R call is shown.')
    return f", as R {call}."


def report(model, found):
    """Print the test after the model; gives back the row for the result table."""
    equations = found["equations"]
    quoted = _list_words(f'"{e}"' for e in equations)
    count = len(equations)
    one = count == 1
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
        were = "were" if one else "were both" if count == 2 else "were all"
        sentence = _p_sentence(p, if_none=f"{quoted} {were} truly so",
                               this=f"a difference from {'it' if one else 'them'} this big or bigger",
                               not_shown=f"that {quoted} {'holds' if one else 'hold'}; the data cannot tell")
        print(f"Test of {quoted}{'' if one else ' together'}: {shown}. {sentence}")
    for label in found["odd"]:
        print(f'Note: "{label}" is read as the name of the column "{label}" (the longest name that fits); to mean '
              'a sum or a difference of terms, write spaces around + and -, such as "a - b".')
    scale = none = None
    if model.get("link"):
        scale = f"the {model['link']} scale (the estimates above)"
    elif model["kind"] in SCALE:
        scale, none = SCALE[model["kind"]]
    if model.get("standardised"):
        on = f", on {scale}" if scale else ""
        print(f"The equations are about the standardised effects above (each per standard deviation){on}.")
    elif none:
        print(f'The equations are about the effects on {scale}, so "... = 0" means {none}.')
    elif scale:
        print(f"The equations are about the effects on {scale}.")
    if found["lm"]:
        call, test, model_name = f"f_test({_texts(equations)})", "an F test", found["ls_name"]
    else:
        call = f"wald_test({_texts(equations)}, scalar=True)"
        test = "a Wald chi-square test (from the effects and their covariance, not a likelihood-ratio test of two fits)"
        model_name = "GLM"
    robust = _sm_robust(model, found) if found["robust"] else ""
    print(f"Method: statsmodels {model_name} {call}{robust}, {test}{_r_part(model, found)}")
    row = {"term": " and ".join(equations) + " (test)", "statistic name": name, "statistic": found["statistic"],
           "degrees of freedom 1": found["df1"], "p-value": p}
    if found["lm"]:
        row["degrees of freedom 2"] = found["df2"]
    return row
