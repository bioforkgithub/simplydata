"""Words that work on a model from explain(): find_model_averages_of, check_model_of, show_rows_that_pull_model
and compare_models. They never change the table.

* find_model_averages_of("marks", for_each_group_in="school", using=["hours", "breakfast"]): the average the
  model gives for each group, with the number columns held at their averages and the other group
  columns counted equally, and every pair of groups compared with Tukey's adjustment. R
  emmeans::emmeans() and pairs() themselves (no Python package gives emmeans' reference grid),
  for every outcome of explain() (chances of each group for ordered groups and groups).
* check_model_of("marks", using=[...]): the four pictures of R plot(lm()), from statsmodels
  (OLSInfluence / GLMInfluence) and drawn with the chart words; with grouped_by= the pictures
  of R plot(lmer) and qqnorm(ranef()).
* show_rows_that_pull_model("marks", using=[...]): the rows that change the model most, by Cook's
  distance, with their leverage and studentised residual (statsmodels OLSInfluence /
  GLMInfluence, as R cooks.distance(), hatvalues() and rstudent()); with grouped_by= the
  groups, by R lme4 influence().
* compare_models("marks", using=["hours"], against=["hours", "breakfast"]): an F test (least
  squares, quasi-Poisson, Gamma) or a likelihood-ratio test (the other outcomes, and mixed models
  refitted by maximum likelihood) of the smaller model against the bigger one, as R
  anova(m0, m1), with AIC and BIC for each.
"""

from __future__ import annotations

from .._typing import _Same

import itertools
import math
import re
import warnings

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, friendly
from .models import EXAMPLE, _list_words, _other_effects, _quoted, _r_name
from .stat_tests import _label, _labels_apart, _lost_groups_note, _num, _skipped_note, _whole
from .summaries import _p_clause, _p_shown

HELP_NONE = "the extra columns truly did not help"  # compare_models: the p-value sentence (W2)
# compare_models(test_method=) for models where neither holds all the columns of the other (statsmodels batch 2, 2.10):
# value -> (name in sentences, statistic name, statsmodels function)
NON_NESTED = {"j": ("J test", "t", "compare_j"), "cox": ("Cox test", "z", "compare_cox"),
              "combined model": ("Combined-model test", "F", "compare_encompassing")}
NON_NESTED_SPELLINGS = {"j test": "j", "encompassing": "combined model"}

# every outcome of explain(); emmeans follows each of their models
AVERAGE_OUTCOMES = ("numbers", "yes or no", "counts", "counts (overdispersed)", "counts that vary a lot",
                    "positive numbers", "shares", "counts with many zeros", "ordered groups", "groups")
# outcomes whose model the influence measures and pictures of R plot(glm()) cover (statsmodels GLMInfluence)
CHECK_OUTCOMES = ("numbers", "yes or no", "counts", "counts (overdispersed)", "counts that vary a lot",
                  "positive numbers")
MORE_OUTCOMES = ("ordered groups", "groups", "shares", "counts with many zeros")
AVERAGES_EXAMPLE = ('with sdata.get_example("school"): table.find_model_averages_of("marks", for_each_group_in="school", '
                    'using=["hours", "breakfast"])')
AVERAGE_WORDS = {"numbers": "average", "yes or no": "chance of yes", "counts": "average count",
                 "counts (overdispersed)": "average count", "counts that vary a lot": "average count",
                 "positive numbers": "average", "shares": "average share", "counts with many zeros": "average count",
                 "ordered groups": "chance", "groups": "chance"}
RATIO_PAIRS = {"yes or no": "odds ratio", "counts": "rate ratio", "counts (overdispersed)": "rate ratio",
               "counts that vary a lot": "rate ratio", "positive numbers": "ratio of averages"}
# emmeans' names for its degrees-of-freedom methods, as printed
DF_METHODS = {"kenward-roger": "Kenward-Roger", "satterthwaite": "Satterthwaite", "asymptotic": "asymptotic (z)"}


def model_call(model, pieces, grouped_by=None) -> str:
    """The R call of the model, for the method sentences."""
    formula = f"{_r_name(model['column'])} ~ " + " + ".join(pieces)
    family = "binomial" if model["outcome"] == "yes or no" else "poisson"
    g = _r_name(str(grouped_by)) if grouped_by is not None else ""
    inner = (model.get("grouping") or {}).get("inner")
    if inner:
        g = f"{g}/{_r_name(inner)}"
    return {"lm": f"lm({formula})", "binomial": f"glm({formula}, family = binomial)",
            "poisson": f"glm({formula}, family = poisson)",
            "quasipoisson": f"glm({formula}, family = quasipoisson)", "negbin": f"MASS::glm.nb({formula})",
            "gamma": f'glm({formula}, family = Gamma(link = "log"))', "shares": f"betareg::betareg({formula})",
            "zeros": f'pscl::zeroinfl({formula}, dist = "poisson")', "ordered": f"MASS::polr({formula})",
            "multinom": f"nnet::multinom({formula})", "mixed": f"lme4::lmer({formula} + (1 | {g}))",
            "glmm": f"lme4::glmer({formula} + (1 | {g}), family = {family})",
            "gee": f"geepack::geeglm({formula}, id = {g}, family = "
                   f"{'gaussian' if model['outcome'] == 'numbers' else family}, corstr = \"exchangeable\")",
            }[model["kind"]]


def _gee_score_test(small, big):
    """compare_models(effects="for the whole population") (follow-ups 2026-12-03): statsmodels
    GEE.compare_score_test(), the bigger GEE scored at the smaller one, fitted as explain() fits GEE (exchangeable,
    ddof_scale=0). Gives statsmodels' dict: statistic, df and p-value."""
    import statsmodels.api as sm

    family = {"numbers": sm.families.Gaussian, "yes or no": sm.families.Binomial,
              "counts": sm.families.Poisson}[big["outcome"]]
    y, groups = np.asarray(big["y"], dtype=float), big["groups"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fitted = sm.GEE(y, small["X"], groups=groups, family=family(), cov_struct=sm.cov_struct.Exchangeable()).fit(
            maxiter=200, ctol=1e-10, ddof_scale=0)
        return sm.GEE(y, big["X"], groups=groups, family=family(),
                      cov_struct=sm.cov_struct.Exchangeable()).compare_score_test(fitted)


# compare_averages_of(matched_by=, test_method=): the correction of the repeated groups (book gaps, batch E1, N05):
# value -> (name in sentences, afex anova(correction =))
REPEATED_CORRECTIONS = {"greenhouse-geisser": ("Greenhouse-Geisser", "GG"), "huynh-feldt": ("Huynh-Feldt", "HF")}
REPEATED_CORRECTION_SPELLINGS = {"gg": "greenhouse-geisser", "greenhouse geisser": "greenhouse-geisser",
                                 "hf": "huynh-feldt", "huynh feldt": "huynh-feldt", "less strict": "huynh-feldt"}


def _repeated_correction(test_method):
    """The repeated-groups correction that test_method= names ("greenhouse-geisser", "huynh-feldt"), or None."""
    if not isinstance(test_method, str):
        return None
    text = test_method.strip().lower()
    text = REPEATED_CORRECTION_SPELLINGS.get(text, text)
    return text if text in REPEATED_CORRECTIONS else None


def _correction_kind(term, eps, levels):
    """How the correction applies to one ANOVA term: None (only independent groups), "corrected" (afex
    applied it: epsilon finite and below 1), "two" (every repeated column in the term has two groups: nothing
    to correct), "unknown" (more groups, but afex gave no epsilon: the df are not corrected) or "one"
    (epsilon 1, or for Huynh-Feldt above 1, which afex uses as 1: nothing to correct). eps: term -> the epsilon
    of the correction chosen; levels: the number of groups of each repeated column."""
    repeated = [part for part in term.split(" : ") if part in levels]
    if not repeated:
        return None
    epsilon = eps.get(term, math.nan)
    if math.isfinite(epsilon) and epsilon < 1:
        return "corrected"
    if all(levels[c] == 2 for c in repeated):
        return "two"
    return "unknown" if math.isnan(epsilon) else "one"


def _correction_words(kind, name="Greenhouse-Geisser", epsilon=1.0) -> str:
    """The words after the df of one term, true for its kind (name: "Greenhouse-Geisser" or "Huynh-Feldt")."""
    if kind == "one" and epsilon > 1:  # only Huynh-Feldt's can be above 1; afex (R car) uses 1
        return f" ({name} epsilon {_num(epsilon)}, used as 1, so no correction is made)"
    return {None: "", "corrected": f" ({name} corrected)",
            "two": " (two matched groups, so no correction is needed)",
            "unknown": f" (afex could not estimate {name}'s epsilon, so the degrees of freedom are not corrected)",
            "one": f" ({name} epsilon 1, so no correction is needed)"}[kind]


def _correction_method(kinds, name="Greenhouse-Geisser", code="GG") -> str:
    """The Method sentence's words on the correction, true for each repeated term (kinds: term -> kind)."""
    by_kind = {}
    for term, kind in kinds.items():
        if kind:
            by_kind.setdefault(kind, []).append(term)
    every = len(by_kind) == 1
    corrected = (f"{name}'s epsilon (anova(correction = \"{code}\")), which allows for repeated values being "
                 "more alike in some pairs of groups than others")
    if code == "HF":
        corrected += "; Huynh-Feldt's epsilon is never below Greenhouse-Geisser's, so it corrects less"
    one = "is 1 or more, which afex uses as 1" if code == "HF" else "is 1"
    if every and "corrected" in by_kind:
        return "the degrees of freedom of the repeated groups are corrected with " + corrected
    if every and "two" in by_kind:
        return ("with two matched groups each person has one difference, so there is nothing for "
                f"{name}'s correction to correct and the degrees of freedom are left as they are")
    if every and "one" in by_kind:
        return (f"{name}'s epsilon {one} (anova(correction = \"{code}\")), so the degrees of freedom need "
                "no correction")

    def named(terms):
        return _list_words(_quoted(t) for t in terms)

    parts = []
    if "corrected" in by_kind:
        parts.append(f"the degrees of freedom of {named(by_kind['corrected'])} are corrected with {corrected}")
    if "two" in by_kind:
        parts.append(f"{named(by_kind['two'])} {'has' if len(by_kind['two']) == 1 else 'have'} two matched groups, "
                     f"so there is nothing for {name}'s correction to correct")
    if "one" in by_kind:
        parts.append(f"for {named(by_kind['one'])}, {name}'s epsilon {one}, so no correction is needed")
    if "unknown" in by_kind:
        parts.append(f"afex could not estimate {name}'s epsilon for {named(by_kind['unknown'])} (for "
                     "example with too few people for the number of groups, or with no spread in the differences), so "
                     f"{'its' if len(by_kind['unknown']) == 1 else 'their'} degrees of freedom are not corrected")
    return "; ".join(parts)


def _group_order(labels):
    """Group names in order: by value when every name is a number (1, 2, ..., 10), else alphabetically."""
    labels = sorted(set(labels))
    try:
        return sorted(labels, key=float)
    except ValueError:
        return labels


class ModelToolWords:
    # ------------------------------------------------------------------ one checked model
    def _groups_inside(self, step, grouped_by):
        """grouped_by="school" or ["school", "class"] (classes inside schools): gives (outer, inner or None)."""
        return self._read_nested(step, grouped_by, None, "wald", "for the average group", False, None)

    def _one_model(self, step, column, using, outcome, grouped_by=None, in_order=None, inner=None, fit=True,
                   grouping=None):
        """Check the inputs as explain() does and fit the model (the rows with every cell given); the
        ordered-groups, groups, shares and many-zeros models are only set up (R fits them). inner= is the
        inner group column of grouped_by=[outer, inner]."""
        terms, pieces, variables, raw, missing, kinds = self._model_parts(
            step, column, using, outcome, grouped_by, "leave out")
        names = [column] + variables + ([grouped_by] if grouped_by is not None else [])
        if inner is not None:
            self._model_parts(step, column, using, outcome, inner, "leave out")  # the same checks for the inner column
            raw[inner], missing[inner], kinds[inner] = self._inner_column(inner)
            names.append(inner)
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        _skipped_note(int((~keep).sum()), names)
        if outcome in MORE_OUTCOMES:
            return self._more_model(step, column, outcome, terms, variables, raw, kinds, keep, in_order), pieces
        if in_order is not None:
            raise SimplydataError('in_order= gives the order of the groups for outcome="ordered groups".')
        model = self._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep,
                                grouping={"inner": inner} if inner is not None else grouping, fit=fit)
        return model, pieces

    # ------------------------------------------------------------------ find_model_averages_of
    @friendly(renamed={"for_each": "for_each_group_in"})
    def find_model_averages_of(self, column=None, for_each_group_in=None, using=None, outcome="numbers", grouped_by=None,
                               in_order=None, comparing="each pair", within_each_group_in=None, over_range_of=None,
                               with_picture=False):
        """The average the model gives for each group, once the other columns are allowed for.

        table = sdata.get_example("school")
        table.find_model_averages_of("marks", for_each_group_in="school", using=["hours", "breakfast"])
        The model is the one explain() fits from using= (for_each_group_in= is added if it is not in
        using=). Number columns are held at their averages and the other group columns are
        counted equally, so the groups are compared on an equal footing (adjusted averages,
        also called estimated marginal means). Then every pair of groups is compared, with
        Tukey's adjustment for making many comparisons. outcome="yes or no" gives the chance
        of yes in each group and odds ratios for the pairs; the count outcomes the average count
        and rate ratios; "positive numbers" the average and ratios; "shares" the average share;
        "ordered groups" and "groups" the chance of each of the outcome's groups (column "model chance"
        instead of "model average"). grouped_by= uses
        the mixed model (grouped_by=["school", "class"] for classes inside schools). Done by R emmeans::emmeans() and pairs() (needs R: pip install
        "simplydata[r]"). Gives back a table with one row per group and one per pair. Other name:
        marginal means (R emmeans).
        comparing="each with the first" compares each group with the first (a control) instead of
        every pair; also "each with the next", "each with the average of the ones before"
        (Helmert), "each with the average", "trend" (groups in order) or your own weights as a dict
        (R emmeans contrast(), with emmeans' adjustment for each, printed). in_order=[...] gives the
        order of the for_each_group_in= groups (the first is the control of "each with the first");
        for outcome="ordered groups" it keeps its meaning there, the order of the outcome's groups. within_each_group_in="sex" compares the groups within each sex (simple
        effects), after the interaction test (R emmeans joint_tests()). over_range_of="hours" gives
        the model average at 50 evenly spaced values of hours, ready to draw (R emmeans(at =)).
        with_picture=True gives back a chart instead of the table: with over_range_of=, the line of model
        averages with its 95 % band (one colour for each group of for_each_group_in=); without it, one dot for
        each group with its 95 % interval. The chart draws the numbers emmeans gave; the pairs are not drawn.
          table.find_model_averages_of("marks", over_range_of="hours", using=["hours", "breakfast"], with_picture=True)
        """
        step = "find_model_averages_of"
        if not isinstance(with_picture, bool):
            raise SimplydataError("with_picture= takes True or False.")
        if with_picture and (comparing != "each pair" or within_each_group_in is not None):
            raise SimplydataError("with_picture=True draws the model averages, not comparisons of them; comparing= and "
                                  "within_each_group_in= give comparisons. Leave out with_picture= to get their table.")
        # S3a-3 (checking and comparing): contrasts, simple effects and averages across a range (checking_more.py)
        if (comparing != "each pair" or within_each_group_in is not None or over_range_of is not None
                or (in_order is not None and outcome not in ("ordered groups", "groups"))):
            from .checking_more import averages_compared

            return averages_compared(self, column, for_each_group_in, using, outcome, grouped_by, in_order, comparing,
                                     within_each_group_in, over_range_of, with_picture)
        grouped_by, inner = self._groups_inside(step, grouped_by)
        self._need_name(step, "the column to explain", column, AVERAGES_EXAMPLE)
        self._need_name(step, "for_each_group_in=", for_each_group_in, AVERAGES_EXAMPLE)
        self._need_columns(column, for_each_group_in)
        if outcome not in AVERAGE_OUTCOMES:
            self._check_choice(step, "outcome", outcome, AVERAGE_OUTCOMES)
        if using is None:
            using = [for_each_group_in]
        using = [using] if isinstance(using, str) else list(using) if isinstance(using, (list, tuple)) else using
        if not isinstance(using, list):
            raise SimplydataError(f"{step}() needs using= as a list of column names.\nFor example, {AVERAGES_EXAMPLE}")
        added = not any(for_each_group_in in [p.strip().strip("`") for p in item.replace("*", ":").split(":")]
                        for item in using if isinstance(item, str))
        if added:
            using = using + [for_each_group_in]
        model, pieces = self._one_model(step, column, using, outcome, grouped_by, in_order, inner=inner)
        if model["kinds"][for_each_group_in] != "group":
            raise SimplydataError(f'for_each_group_in="{for_each_group_in}" holds numbers; find_model_averages_of() gives an average for '
                                  "each group of a text (group) column. For a number column, explain() gives its "
                                  "slope.")
        from .models_r import emmeans_table

        out = emmeans_table(model, for_each_group_in)
        column_words = _quoted(column)
        chances = model["kind"] in ("ordered", "multinom")
        what = AVERAGE_WORDS[outcome]
        ratio = bool(np.atleast_1d(out["ratio"])[0])
        pair_what = RATIO_PAIRS.get(outcome, "ratio") if ratio else (
            "difference in chance" if chances else "difference")
        held = [v for v in model["variables"] if v != for_each_group_in and model["kinds"][v] == "number"]
        others = [v for v in model["variables"] if v != for_each_group_in and model["kinds"][v] == "group"]
        how = []
        if held:
            how.append(_list_words(f'"{v}" held at its average ({_num(float(np.mean(model["data"][v])))})'
                                   for v in held))
        if others:
            how.append(f"the groups of {_list_words(_quoted(v) for v in others)} counted equally")
        how_text = f", with {' and '.join(how)}" if how else ""
        # one block per group of the outcome (ordered groups, groups), otherwise a single block
        cls = [str(c) for c in out["cls"]] if chances else [None] * len(out["level"])
        pcls = [str(c) for c in out["pcls"]] if chances else [None] * len(out["contrast"])
        classes = list(dict.fromkeys(cls))
        levels = list(dict.fromkeys(str(v) for v in out["level"]))
        pairs = list(itertools.combinations(levels, 2))
        joiner = " / " if ratio else " - "
        if chances:
            print(f'Model chances of each {column_words} group for each "{for_each_group_in}" ({model["n"]} rows){how_text}:')
        else:
            print(f'Model averages of {column_words} for each "{for_each_group_in}" ({model["n"]} rows){how_text}:')
        for c in classes:
            indent = "  "
            if c is not None:
                print(f"  {column_words} {c}:")
                indent = "    "
            for i in (i for i in range(len(out["level"])) if cls[i] == c):
                print(f"{indent}{out['level'][i]}: {what} {_num(out['average'][i])} (95 % CI {_num(out['low'][i])} to "
                      f"{_num(out['high'][i])})")
        adjust = (f"Tukey's adjustment for {len(pairs)} comparisons" if len(pairs) > 1 else
                  "one pair, so nothing to adjust for")
        within = f" within each {column_words} group" if chances else ""
        if len(pairs) > 1:  # adjusted p-values are said plainly (W2)
            def pair_p(p):
                return "Tukey-adjusted " + _p_shown(p)
        else:
            def pair_p(p):
                return _p_clause(p, "the two groups truly did not differ")
        print(f"Each pair of groups ({pair_what}, {adjust}){within}:")
        word = "against" if ratio else "minus"
        # each pair from the groups themselves, in emmeans pairs() order (1-2, 1-3, ..., 2-3, ...) within each block:
        # emmeans' own labels cannot be split back when a group's name holds " - " or " / "
        contrasts = [pairs[i % len(pairs)] for i in range(len(out["contrast"]))]
        for i, (a, b) in enumerate(contrasts):
            where = f"{pcls[i]}: " if chances else ""
            print(f"  {where}{a} {word} {b}: {pair_what} {_num(out['difference'][i])} (95 % CI {_num(out['plow'][i])} "
                  f"to {_num(out['phigh'][i])}); {pair_p(float(out['p'][i]))}.")
        from .models_more import no_row_note, one_end_note, print_endless

        if ratio:
            print_endless(model, f"the {pair_what}")
        if chances:
            note = one_end_note(model, column) if model["kind"] == "ordered" else no_row_note(model, column)
            if note:
                print(note)
            if any(low < 0 and high > 1 for low, high in zip(out["low"], out["high"])):
                print("Note: an interval that runs from below 0 to above 1 holds every chance there is, so the rows say "
                      "nothing about that chance: they are too few for this model (R emmeans gives the interval by the "
                      "normal curve, which does not stop at 0 or 1).")
        call = model_call(model, pieces, grouped_by)
        yes = f" ({model['yes_words']})" if model.get("yes_words") else ""
        spec = f"~ {_r_name(for_each_group_in)} | {_r_name(column)}" if chances else f"~ {_r_name(for_each_group_in)}"
        scale = ', mode = "prob"' if chances else "" if outcome == "numbers" else ', type = "response"'
        tukey = ", with Tukey's adjustment for the intervals and p-values of the pairs" if len(pairs) > 1 else ""
        df_words = ""
        if model["kind"] == "mixed":  # the method emmeans itself used, read from its summary
            method = DF_METHODS.get(out["df_method"], out["df_method"] or "unknown")
            df_words = f", {method} degrees of freedom (as emmeans chose them for {model['n']} rows)"
        print(f"Method: the model {call}{yes}, then R emmeans::emmeans(m, {spec}{scale}) and pairs(){tukey}"
              f"{df_words}.")
        if added:
            print(f'Note: "{for_each_group_in}" was not in using=, so it was added to the model.')
        if any(for_each_group_in in term and len(term) > 1 for term in model["terms"]):
            print(f'Note: "{for_each_group_in}" is part of an interaction, so its averages are averaged over the other '
                  "column in it; look at the interaction itself with explain() too.")
        if ratio:
            print(f"The pairs are ratios: 1 means no difference ({pair_what} of the first group to the second).")
        self._closing_words(out["p"])
        rows = []
        for i in range(len(out["level"])):
            row = {"term": str(out["level"][i])}
            if chances:
                row[f"{column} group"] = cls[i]
            row.update({"model chance" if chances else "model average": float(out["average"][i]),
                        "95 % CI low": float(out["low"][i]), "95 % CI high": float(out["high"][i]), "standard error": float(out["se"][i]),
                        "degrees of freedom": float(out["df"][i])})
            rows.append(row)
        for i, (a, b) in enumerate(contrasts):
            row = {"term": f"{a}{joiner}{b}"}
            if chances:
                row[f"{column} group"] = pcls[i]
            row.update({pair_what: float(out["difference"][i]), "95 % CI low": float(out["plow"][i]),
                        "95 % CI high": float(out["phigh"][i]), "standard error": float(out["pse"][i]),
                        "degrees of freedom": float(out["pdf"][i]), "statistic": float(out["stat"][i]),
                        "p-value (Tukey)": float(out["p"][i])})
            rows.append(row)
        if with_picture:
            from .checking_more import averages_picture

            return averages_picture(self, [r for r in rows if "p-value (Tukey)" not in r], for_each_group_in, column,
                                    f"{column} group" if chances else None)
        return self._rows_table(rows)

    def _rows_table(self, rows):
        keys = list(dict.fromkeys(k for r in rows for k in r))
        data = {key: [r.get(key, math.nan) for r in rows] for key in keys}
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    @staticmethod
    def _closing_words(p_values):
        if any(float(p) >= 0.05 for p in p_values):
            print("A large p-value does not show that there is no difference, only that the data cannot tell.")

    # ------------------------------------------------------------------ compare_averages_of(matched_by=)
    def _matched_rows(self, column, for_each, matched_by):
        """The rows of compare_averages_of(..., matched_by=): the values, the matched names and the groups of each
        for_each_group_in= column (empty cells skipped with a note), and which columns change within a "matched_by"
        (within) and which do not (between). Shared by afex (repeated_anova) and WRS2 (book gaps, batch C)."""
        step = "compare_averages_of"
        example = ('with sdata.get_example("marks"): table.compare_averages_of("marks", for_each_group_in="subject", '
                   'matched_by="name")')
        self._need_name(step, "the column", column, example)
        columns = [for_each] if isinstance(for_each, str) else list(for_each) if isinstance(for_each, (list, tuple)) \
            else None
        if not columns or not all(isinstance(c, str) for c in columns):
            raise SimplydataError(f"{step}() needs for_each_group_in= with the group column (or a list of them).\n"
                                  f"For example, {example}")
        self._need_name(step, "matched_by=", matched_by, example)
        self._need_columns(column, matched_by, *columns)
        if len(set([column, matched_by, *columns])) < len(columns) + 2:
            raise SimplydataError("The column, for_each_group_in= and matched_by= must be different columns.")
        frame = self._frame
        if not frame.schema[column].is_numeric():
            raise SimplydataError(f'compare_averages() needs numbers in "{column}".')
        values = frame[column].cast(nw.Float64).to_numpy().astype(float)
        ids = frame[matched_by].to_list()
        groups = {c: frame[c].to_list() for c in columns}
        empty = np.isnan(values) | np.array([v is None for v in ids])
        for c in columns:
            empty |= np.array([v is None or (isinstance(v, float) and math.isnan(v)) for v in groups[c]])
        _skipped_note(int(empty.sum()), [column, matched_by, *columns])
        keep = ~empty
        y = values[keep]
        ids = _labels_apart(matched_by, [v for v, k in zip(ids, keep) if k])
        for c in columns:
            left = [v for v, k in zip(groups[c], keep) if k]
            _lost_groups_note(c, groups[c], left)
            groups[c] = _labels_apart(c, left)
        within, between = [], []
        for c in columns:
            seen = {}
            for person, g in zip(ids, groups[c]):
                seen.setdefault(person, set()).add(g)
            if len(set(groups[c])) < 2:
                raise SimplydataError(f'"{c}" needs at least 2 groups.')
            (between if all(len(v) == 1 for v in seen.values()) else within).append(c)
        if not within:
            raise SimplydataError(f'Each "{matched_by}" is in only one group of {_list_words(_quoted(c) for c in columns)}, '
                                  "so nothing is matched. Leave out matched_by= to compare independent groups.")
        return y, ids, groups, within, between, columns

    def _repeated_averages(self, column, for_each, matched_by, correction="greenhouse-geisser"):
        """compare_averages(..., matched_by=): a repeated-measures or mixed ANOVA, R afex::aov_ez(), with the
        Greenhouse-Geisser or (test_method="huynh-feldt") the Huynh-Feldt correction."""
        label, code = REPEATED_CORRECTIONS[correction]
        y, ids, groups, within, between, columns = self._matched_rows(column, for_each, matched_by)
        safe = {c: f"f{i}" for i, c in enumerate(columns)}
        from .models_r import repeated_anova

        # each group goes to R as a plain code (L1, L2, ...) and comes back by name: afex makes R names of the
        # groups (make.names: "1" becomes "X1", "a b" becomes "a.b"), which are not the names in the table
        # (codes differ between columns, L0x1 and L1x1, so a note from afex can be put back into names)
        codes = {c: {g: f"L{k}x{i + 1}" for i, g in enumerate(_group_order(groups[c]))}
                 for k, c in enumerate(columns)}
        named = {c: {code: g for g, code in codes[c].items()} for c in columns}
        coded = {c: [codes[c][g] for g in groups[c]] for c in columns}
        every_code = {code: g for c in columns for code, g in named[c].items()}

        def say_names(note):
            return re.sub(r"(?<![A-Za-z0-9])L\d+x\d+(?!\d)", lambda m: every_code.get(m.group(0), m.group(0)), note)

        out = repeated_anova(y, ids, {safe[c]: coded[c] for c in within}, {safe[c]: coded[c] for c in between},
                             note_words=say_names, correction=code)
        back = {v: k for k, v in safe.items()}

        def name(term):
            return " : ".join(back.get(p, p) for p in str(term).split(":"))

        terms = [name(t) for t in np.atleast_1d(out["term"])]
        gg = dict(zip((name(t) for t in np.atleast_1d(out["gg_term"])), np.atleast_1d(out["gg"]).astype(float)))
        hf = dict(zip((name(t) for t in np.atleast_1d(out["gg_term"])), np.atleast_1d(out["hf"]).astype(float)))
        eps = hf if code == "HF" else gg
        sph = {name(t): (float(w), float(p)) for t, w, p in zip(np.atleast_1d(out["sph_term"]),
                                                                  np.atleast_1d(out["sph_w"]),
                                                                  np.atleast_1d(out["sph_p"]))}
        subjects = int(np.atleast_1d(out["subjects"])[0])
        kind = "repeated-measures ANOVA" if not between else "mixed ANOVA (repeated and independent groups)"
        print(f'Comparing the average "{column}" with a {kind}: {subjects} "{matched_by}" each measured in every '
              f"group of {_list_words(_quoted(c) for c in within)}"
              + (f", in groups of {_list_words(_quoted(c) for c in between)}" if between else "") + ".")
        left_out = len(set(ids)) - subjects
        if left_out > 0:
            print(f'  Note: {left_out} "{matched_by}" left out by afex (not measured in every group); the averages '
                  "below are of the rest.")
        long_y = np.atleast_1d(out["long_y"]).astype(float)
        for c in columns:  # the averages of the rows afex analysed (a$data$long), so people it left out are not in
            averages = {}
            for g, v in zip((named[c][str(x)] for x in np.atleast_1d(out[f"long_{safe[c]}"])), long_y):
                averages.setdefault(g, []).append(v)
            ordered = _group_order(averages)
            print(f'  average "{column}" for each "{c}": '
                  + ", ".join(f"{g} {_num(float(np.mean(averages[g])))}" for g in ordered))
        rows, kinds = [], {}
        levels = {c: len(set(groups[c])) for c in within}
        for i, term in enumerate(terms):
            f, df1, df2 = float(out["f"][i]), float(out["numdf"][i]), float(out["dendf"][i])
            p, ges = float(out["p"][i]), float(out["ges"][i])
            interaction = " : " in term
            what = "the interaction " + term if interaction else f'"{term}"'
            null = ("the differences were truly the same in every group" if interaction
                    else "the averages truly did not differ")
            kinds[term] = _correction_kind(term, eps, levels)
            corrected = _correction_words(kinds[term], label, eps.get(term, math.nan))
            print(f"  {what}: F = {_num(f)}, df = {_num(df1)} and {_num(df2)}{corrected}, generalised eta-squared "
                  f"{_num(ges)}; {_p_clause(p, null)}.")
            row = {"term": term, "statistic name": "F", "statistic": f, "degrees of freedom 1": df1,
                   "degrees of freedom 2": df2, "p-value": p, "generalised eta-squared": ges,
                   "Greenhouse-Geisser epsilon": gg.get(term, math.nan), "Huynh-Feldt epsilon": hf.get(term, math.nan)}
            if term in sph:
                row.update({"Mauchly W": sph[term][0], "Mauchly p-value": sph[term][1]})
            rows.append(row)
        for term, (w, p) in sph.items():
            print(f"  Sphericity of {term} (Mauchly's test, W = {_num(w)}): {_p_clause(p, 'the spread of the differences was truly the same')}; "
                  f"Greenhouse-Geisser epsilon {_num(gg.get(term, math.nan))}, Huynh-Feldt epsilon "
                  f"{_num(hf.get(term, math.nan))}"
                  + (" (used as 1)" if code == "HF" and hf.get(term, math.nan) > 1 else "") + ".")
        b = f", between = {_list_words(_quoted(c) for c in between)}" if between else ""
        how = _correction_method(kinds, label, code)
        print(f'Method: R afex::aov_ez(id = "{matched_by}", dv = "{column}", within = '
              f"{_list_words(_quoted(c) for c in within)}{b}) with type 3 tests; {how}. Generalised "
              "eta-squared: the share of the differences explained.")
        if any(len(set(groups[c])) > 2 for c in within):
            first = within[0]
            print(f'To see which groups differ: table.find_model_averages_of("{column}", for_each_group_in="{first}", '
                  f'grouped_by="{matched_by}").')
        self._closing_words([r["p-value"] for r in rows])
        return self._rows_table(rows)

    # ------------------------------------------------------------------ statsmodels results of a model
    @staticmethod
    def _statsmodels_fit(model):
        """The same model as a statsmodels results object (OLS or GLM), for its influence measures."""
        import statsmodels.api as sm

        from .models import _glm

        if model["kind"] == "lm":
            return sm.OLS(model["y"], model["X"]).fit(method="qr")
        family = {"binomial": "binomial", "negbin": "negbin", "gamma": "gamma"}.get(model["kind"], "poisson")
        return _glm(model["X"], model["y"], family, scale="X2" if model["kind"] in ("quasipoisson", "gamma") else None,
                    alpha=model["fit"].get("alpha"))

    def _check_kind(self, step, outcome, allowed=CHECK_OUTCOMES):
        if outcome not in allowed:
            self._check_choice(step, "outcome", outcome, allowed)

    @staticmethod
    def _influence(model, result):
        """Fitted values, residuals and influence measures, each as R gives them for plot(lm) and
        influence.measures(): statsmodels OLSInfluence (least squares) or GLMInfluence (GLMs)."""
        # GLMs: the hat values from the expected information (observed=False), as R hatvalues(); the same as
        # the observed one for the usual links of yes/no and counts, not for Gamma and negative binomial
        influence = result.get_influence() if model["kind"] == "lm" else result.get_influence(observed=False)
        hat = np.asarray(influence.hat_matrix_diag)
        cooks = np.asarray(influence.cooks_distance[0])
        if model["kind"] == "lm":
            return dict(fitted=np.asarray(result.fittedvalues), residual=np.asarray(result.resid),
                        standardised=np.asarray(influence.resid_studentized_internal),
                        pearson=np.asarray(influence.resid_studentized_internal),
                        studentised=np.asarray(influence.resid_studentized_external), hat=hat, cooks=cooks,
                        x_name="fitted value")
        # GLMs, as R 4.6 plot(glm): Pearson residuals against the linear predictor; standardised deviance
        # residuals (R rstandard(type = "deviance")) for the Q-Q picture; standardised Pearson residuals
        # (R rstandard(type = "pearson"), statsmodels resid_studentized) for scale-location and leverage
        pearson = np.asarray(influence.resid_studentized)
        deviance = np.asarray(result.resid_deviance)
        return dict(fitted=np.asarray(result.predict(which="linear")), residual=np.asarray(result.resid_pearson),
                    standardised=deviance / np.sqrt(float(result.scale) * (1 - hat)),
                    pearson=pearson, studentised=None, hat=hat, cooks=cooks,
                    x_name="predicted value (on the link scale)")

    @staticmethod
    def _qq(values):
        """R qqnorm() and qqline(): the normal quantiles of ppoints(n) ((i - a) / (n + 1 - 2a), a = 3/8 up to
        10 values, else 1/2; statsmodels ProbPlot) and the line through the first and third quartiles
        (quantile type 7, R's default)."""
        import statsmodels.api as sm
        from scipy import stats

        values = np.asarray(values, dtype=float)
        qq = sm.ProbPlot(values, a=3 / 8 if len(values) <= 10 else 0.5)
        q_y = np.percentile(values, [25, 75])
        q_x = stats.norm.ppf([0.25, 0.75])
        slope = float((q_y[1] - q_y[0]) / (q_x[1] - q_x[0]))
        return dict(theoretical=np.asarray(qq.theoretical_quantiles), ordered=np.asarray(qq.sorted_data),
                    slope=slope, intercept=float(q_y[0] - slope * q_x[0]))

    @staticmethod
    def _qq_chart(qq, y_name, title):
        import pandas as pd

        from ..chart import chart as make_chart

        frame = pd.DataFrame({"normal quantile": qq["theoretical"], y_name: qq["ordered"]})
        made = make_chart(frame).draw_dots(x="normal quantile", y=y_name)
        return made.draw_line_with_slope(qq["slope"], intercept=qq["intercept"]).write_title_on_top(title)

    # ------------------------------------------------------------------ check_model_of
    @friendly(renamed={"bayesian": ("test_method", {True: "bayesian", False: None}), "seed": "with_seed"})
    def check_model_of(self, column=None, using=None, outcome="numbers", grouped_by=None, test_method=None, show=None,
                       with_seed=1, sorted_by=None, rows_back=None, effects="for the average group"):
        """Pictures to check a model from explain(), usually four, as R plot(lm(...)).

        table = sdata.get_example("school")
        table.check_model_of("marks", using=["hours", "breakfast"])
        1. Residuals against fitted values: the dots should lie in an even band around 0 with no
        curve (a curve means a straight line does not fit). 2. Normal Q-Q: the dots should lie
        on the line (the residuals follow a bell curve). 3. Scale-location: the line should be
        flat (the spread of the residuals is the same everywhere). 4. Residuals against leverage:
        rows outside the dashed Cook's distance lines pull the model strongly
        (show_rows_that_pull_model() lists them). The same options as explain(); outcome="yes or no",
        the count outcomes and "positive numbers" show the pictures of R plot(glm(...)). The
        numbers come from statsmodels (OLSInfluence, GLMInfluence), the LOWESS lines from
        statsmodels lowess (as R panel.smooth). With grouped_by= (a mixed model) the fourth
        picture is a normal Q-Q of the groups' own starting levels, as R qqnorm(ranef(m));
        grouped_by=["school", "class"] adds a fifth for the classes inside the schools. Without
        grouped_by= it also prints each column's variance inflation factor (how strongly it is
        linked with the others, as R car::vif()).
        Gives back the page of charts: .show() or .save("checks.png").
        effects="for the whole population" with grouped_by= checks the GEE of explain() (within_groups="alike")
        the way R geepack plot.geeglm() does, in one picture: the Pearson residuals against the fitted values,
        with a LOWESS line (statsmodels GEE resid_pearson and fittedvalues). GEE has no likelihood and no
        influence measures for rows that belong together, so the other pictures are for the mixed model.
        test_method="bayesian" checks the Bayesian model of explain(..., test_method="bayesian") (R rstanarm, seed =
        with_seed): it prints R-hat and effective draws, warns about convergence problems, and draws the
        posterior predictive check: the data against 50 sets of values made up by the fitted model (R
        rstanarm::posterior_predict(), as bayesplot::pp_check). show="prior check" draws the prior
        predictive check instead: 50 sets made up from the prior alone (prior_PD = TRUE), to see whether
        the prior allows only possible values. Gives back the chart.
        For outcome="yes or no" it also runs the Box-Tidwell check of a straight log-odds link: each number column
        of using= (with every value above 0) gets the column times its log added in one refit (statsmodels GLM
        Binomial, as R glm(y ~ x + x:log(x), family = binomial)); a small p-value for that term says the column
        bends on the log-odds scale. Columns with 0 or below are left out, with a note.
        show="what each column adds" draws one added-variable picture for each effect instead (R car::avPlots();
        statsmodels plot_partregress): what is left of the outcome once the other columns are taken out, against what
        is left of the column once the other columns are taken out. The slope of its line is the column's effect in
        the model; a dot far from the others pulls that effect. A group column gets one picture for each of its
        effects, and an interaction one of its own. show="bends in each column" draws one component-plus-residual
        picture for each number column (R car::crPlots(); statsmodels plot_ccpr; group columns cannot bend and are
        left out): the column's part of the prediction plus the residuals, against the column, with the model's
        straight line and a LOWESS line (R crPlots() draws a loess line, so the smooth lines can differ a little). A
        LOWESS line that bends away from the straight line says the column needs a curve (curve_for= on explain()).
        statsmodels does not centre the part, R car does, so the dots sit higher or lower than in R by a fixed
        amount, with the same shape. Both are for outcome="numbers" without grouped_by= or sorted_by=, at most 12
        pictures (bends also without an interaction); each gives back the page of pictures:
          table.check_model_of("marks", using=["hours", "sleep", "breakfast"], show="what each column adds")
          table.check_model_of("marks", using=["hours", "sleep"], show="bends in each column")
        show="numbers" gives back the numbers it prints as a table instead of the pictures: the variance
        inflation factors, the Breusch-Pagan and White tests, the Brier score, Hosmer-Lemeshow test and Box-Tidwell
        test (z, one row per column; yes or no) and the rows with a Cook's distance above 0.5; with test_method="bayesian", R-hat and the
        effective draws of each parameter, the divergent transitions and the posterior predictive check
        (the data against the median and 90 % range of the made-up sets, from R).
        For outcome="numbers" it also runs further tests of the model (statsmodels.stats.diagnostic, as R lmtest):
        the Durbin-Watson statistic (are next-door residuals alike?), the Goldfeld-Quandt test (is the spread
        bigger in the second half?), White's specification test (is the form or spread wrong?) and four tests of
        a straight line (RESET, Harvey-Collier, Rainbow and a Lagrange multiplier test), on the rows in table
        order. sorted_by="week" takes the rows in that order and adds the tests that need time order: Breusch-
        Godfrey and a Lagrange multiplier test (are residuals some rows apart alike?), ARCH (does the spread come
        in bursts?), the OLS-CUSUM and Hansen's tests (do the effects stay the same over time?), and a recursive
        CUSUM picture; rows_back=4 sets how many rows back they look (statsmodels' defaults without it). The
        printout names only the tests that flag a problem; show="numbers" gives every one as a row:
          table = sdata.get_example("sensor")
          table.check_model_of("signal", using=["vibration"], sorted_by="time", rows_back=4, show="numbers")
        """
        step = "check_model_of"
        if rows_back is not None and sorted_by is None:
            raise SimplydataError('rows_back= on check_model_of() goes with sorted_by= (the tests that look some rows '
                                  'back need the time order), for example table.check_model_of("sales", '
                                  'using=["customers"], sorted_by="date", rows_back=4).')
        if rows_back is not None and (isinstance(rows_back, bool) or not isinstance(rows_back, int) or rows_back < 1):
            raise SimplydataError(f"rows_back= is a whole number of rows, 1 or more, such as rows_back=4; not "
                                  f"{rows_back!r}.")
        if sorted_by is not None and (test_method is not None or grouped_by is not None or outcome != "numbers"):
            raise SimplydataError('sorted_by= on check_model_of() adds the tests of time order for a least-squares '
                                  'model: outcome="numbers", without grouped_by= or test_method=.')
        wants = self._check_bayesian(step, test_method)
        if test_method is not None and not wants:
            self._check_choice(step, "test_method", test_method, ("bayesian",))
        if show is not None:
            from .column_pictures import PICTURES

            self._check_choice(step, "show", show, ("numbers", "prior check") + PICTURES)
        if show in ("what each column adds", "bends in each column"):  # book gaps, batch E2 (O20): one picture per column
            from . import column_pictures

            if isinstance(outcome, str):
                from .models import OUTCOME_SPELLINGS

                outcome = OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
            column_pictures.check_options(column, using, outcome, show, [
                ("grouped_by=", grouped_by, None), ("test_method=", test_method, None), ("sorted_by=", sorted_by, None),
                ("rows_back=", rows_back, None), ("effects=", effects, "for the average group"),
                ("with_seed=", with_seed, 1)])
            model, pieces = self._one_model(step, column, using, outcome)
            return column_pictures.draw(self, model, pieces, show)
        if wants or show == "prior check" or with_seed != 1:
            from . import bayes_words

            if not wants:
                raise SimplydataError('show="prior check" and with_seed= go with test_method="bayesian", such as '
                                      'table.check_model_of("marks", using=["hours"], test_method="bayesian", '
                                      'show="prior check").')
            if _other_effects(effects):
                raise SimplydataError('effects="for the whole population" is GEE, which has no Bayesian model here; '
                                      'test_method="bayesian" checks the model of explain(..., test_method='
                                      '"bayesian").\nFor example, ' + f'table.check_model_of("{column}", using='
                                      f'{using!r}, test_method="bayesian")'.replace("'", '"'))
            if isinstance(outcome, str):
                from .models import OUTCOME_SPELLINGS

                outcome = OUTCOME_SPELLINGS.get(outcome.strip().lower(), outcome)
            return bayes_words.check(self, column, using, outcome, grouped_by, bayes_words.check_seed(with_seed), show)
        self._check_kind(step, outcome)
        grouped_by, inner = self._groups_inside(step, grouped_by)
        if show == "numbers" and grouped_by is not None:
            raise SimplydataError('show="numbers" gives the tests check_model_of prints for a model without grouped_by= '
                                  "(variance inflation factors, tests of equal spread, Hosmer-Lemeshow); the check of a "
                                  "mixed model is pictures only. Leave out show= to get the pictures.")
        # effects= as on explain() (follow-ups 2026-12-03): the mixed model, or GEE for the whole population
        grouping = self._check_grouping(step, outcome, grouped_by, None, "wald", effects, "alike", [], {},
                                        column=column)
        if grouping.get("effects") and inner is not None:
            raise SimplydataError(
                'effects="for the whole population" in check_model_of() takes one column in grouped_by= (the GEE '
                'of explain() with within_groups="alike").\nFor example, '
                + f'table.check_model_of("{column}", using={using!r}, grouped_by="{grouped_by}", '
                  f'effects="for the whole population")'.replace("'", '"'))
        model, pieces = self._one_model(step, column, using, outcome, grouped_by, inner=inner,
                                        grouping=grouping or None)
        if grouping.get("effects"):
            return self._check_gee_picture(model, pieces, grouped_by)
        if grouped_by is not None:
            return self._check_mixed_pictures(model, pieces, grouped_by)
        numbers = self._influence(model, self._statsmodels_fit(model))
        ordered = None
        if sorted_by is not None:  # statsmodels batch 2 (2.0 to 2.7): the rows in sorted_by= order
            from .checking_more import model_order

            ordered = model_order(self, model, sorted_by) + (sorted_by, rows_back)
        page = self._check_pictures(model, pieces, numbers, ordered)
        if show != "numbers":
            return page
        return self._check_numbers_table(page._check_numbers)

    @staticmethod
    def _non_nested_tests(first, second, value):
        """compare_models(test_method=) for non-nested models: statsmodels compare_j, compare_cox or
        compare_encompassing, run both ways as R lmtest jtest(), coxtest() and encomptest() give them (statsmodels
        batch 2, 2.10). The first row asks whether the against= model adds to the using= model (the using= model
        is right if not), the second the other way round."""
        from statsmodels.regression.linear_model import OLS
        from statsmodels.stats import diagnostic

        name, statistic_name, function = NON_NESTED[value]
        using = OLS(first["y"], first["X"]).fit()
        against = OLS(second["y"], second["X"]).fit()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if value == "j":  # statsmodels compare_j(x, z) adds the fitted values of x to the model z
                found = [diagnostic.compare_j(against, using, result_object=True)[:2] + (math.nan,),
                         diagnostic.compare_j(using, against, result_object=True)[:2] + (math.nan,)]
            elif value == "cox":  # statsmodels compare_cox(x, z) asks whether the model x is right
                found = [diagnostic.compare_cox(using, against, result_object=True)[:2] + (math.nan,),
                         diagnostic.compare_cox(against, using, result_object=True)[:2] + (math.nan,)]
            else:  # one row per model: "x" is the using= model against the model with both sets of columns
                frame = diagnostic.compare_encompassing(using, against)
                found = [tuple(float(v) for v in frame.iloc[i, :3]) for i in range(2)]
        rows = []
        for (statistic, p, df), (one, other) in zip(found, (("against=", "using="), ("using=", "against="))):
            question = f"does the {one} model add to the {other} model?"
            p, statistic = float(p), float(statistic)
            shown = f"{statistic_name} = {_num(statistic)}" + (f", df = {_whole(df)}" if not math.isnan(df) else "")
            print(f"{name}: {question} ({shown}): "
                  f"{_p_clause(p, f'the {other} model were enough')}.")
            rows.append({"term": f"{name}: {question}", "statistic name": statistic_name, "statistic": statistic,
                         "degrees of freedom": float(df), "p-value": p})
        r_name = {"j": "jtest", "cox": "coxtest"}.get(value, "encomptest")
        print(f"Method: statsmodels {function}, both ways, as R lmtest::{r_name}(). If both p-values are small, "
              "neither model is enough; if neither is, the data cannot choose between them.")
        return rows

    def _check_numbers_table(self, found):
        """check_model_of(..., show="numbers"): the numbers the check printed, as a table (the pictures are left
        out). One row per number: the variance inflation factors, the tests of equal spread (least squares), the
        Brier score and the Hosmer-Lemeshow test (yes or no), and the count of rows with a Cook's distance above
        0.5; then the further tests of a least-squares model (statsmodels batch 2: Durbin-Watson, Goldfeld-Quandt,
        White's specification test, the tests of a straight line, and with sorted_by= the tests of time order).
        Every number is the one printed, from the same statsmodels or R call."""
        rows = []

        def add(check, term, value, df=math.nan, p=math.nan):
            rows.append({"check": check, "term": term, "value": float(value), "df": float(df), "p-value": float(p)})

        for name, (vif, df, adj) in (found.get("vif") or {}).items():
            add("variance inflation factor", name, vif, df)
            if adj is not None:
                add("variance inflation factor on the scale of one column", name, adj, df)
        for key, words in (("breusch_pagan", "Breusch-Pagan test (chi-square)"), ("white", "White's test (chi-square)"),
                           ("hosmer", "Hosmer-Lemeshow test (chi-square)")):
            if key in found:
                statistic, df, p = found[key]
                add(words, "", statistic, df, p)
        if "brier" in found:
            add("Brier score", "", found["brier"])
        from .checking_more import BOX_TIDWELL

        for name, z, p in found.get("box_tidwell") or []:
            add(BOX_TIDWELL, name, z, p=p)
        add("rows with a Cook's distance above 0.5", "", int(np.sum(np.asarray(found["cooks"]) > 0.5)))
        # statsmodels batch 2 (approved 2026-12-03, 2.0 to 2.7): the further tests of a least-squares model
        further = (found.get("further") or {}).get("rows", [])
        for check, value, df, p, _ in further:
            add(check, "", value, df, p)
        if further:
            print("What the further checks ask:")
            for check, _, _, _, meaning in further:
                print(f"  {check}: {meaning}")
        print(f'Gives back the {len(rows)} numbers of the check as a table (show="numbers"); leave out show= for the '
              "pictures.")
        frame = nw.from_dict({k: [r[k] for r in rows] for k in rows[0]}, backend=self._frame.implementation)
        return self._new_table(frame)

    def _check_pictures(self, model, pieces, numbers, ordered=None):
        import pandas as pd

        from ..chart import chart as make_chart
        from ..words.layout import put_in_rows_and_columns

        n, p = model["n"], model["X"].shape[1]
        # R qqnorm() of the standardised (deviance) residuals, and qqline()
        qq = self._qq(numbers["standardised"])
        x_name = numbers["x_name"]
        resid_name = "residual" if model["kind"] == "lm" else "Pearson residual"
        frame = pd.DataFrame({x_name: numbers["fitted"], resid_name: numbers["residual"],
                              "root of |standardised residual|": np.sqrt(np.abs(numbers["pearson"])),
                              "leverage": numbers["hat"], "standardised residual": numbers["pearson"]})
        a = make_chart(frame).draw_dots(x=x_name, y=resid_name).draw_smooth_line().draw_line_at_y(0)
        a = a.write_title_on_top("Residuals against fitted values")
        b = self._qq_chart(qq, "standardised residual", "Normal Q-Q")
        c = make_chart(frame).draw_dots(x=x_name, y="root of |standardised residual|").draw_smooth_line()
        c = c.write_title_on_top("Scale-location")
        d = make_chart(frame).draw_dots(x="leverage", y="standardised residual").draw_smooth_line().draw_line_at_y(0)
        positive = numbers["hat"][numbers["hat"] > 0]
        if len(positive) and float(positive.max()) > float(positive.min()):
            low, top = float(positive.min()), float(positive.max())
            for level in (0.5, 1):  # R plot.lm: Cook's distance contours at 0.5 and 1
                for sign in ("", "-"):
                    d = d.draw_curve(f"y = {sign}sqrt({level} * {p} * (1 - x) / x)", between=[low, top], dashed=True)
            # as R: the y range follows the residuals, so far-away contour lines are cut off
            spread = numbers["pearson"]
            reach = max(float(np.max(np.abs(spread))), 1.0) * 1.15
            d = d.set_range_y(-reach, reach)
        d = d.write_title_on_top("Residuals against leverage")
        column = model["column"]
        timed = ordered is not None
        count = "five" if model["kind"] == "binomial" or timed else "four"
        print(f'Checking the model of "{column}" ({n} rows) in {count} pictures, as R plot({model_call(model, pieces)}):')
        print("  1. residuals against fitted values: an even band around 0, with no curve, means the form fits;")
        if model["kind"] == "binomial":
            # statistics book chapter 9: residuals of yes/no need not follow a bell curve (the mixed model's check
            # leaves this picture out for the same reason)
            print("  2. normal Q-Q: for yes/no the residuals need not follow a bell curve, so dots off the line are no "
                  "sign of a problem here (R draws the picture all the same);")
        elif model["kind"] in ("poisson", "quasipoisson", "negbin"):
            # chapter 9 fix round: the deviance residuals of counts with large values are close to a bell curve
            print("  2. normal Q-Q: for counts with large values the residuals are close to a bell curve, so the "
                  "picture still helps; for small counts they need not follow one, so dots off the line are no sign "
                  "of a problem there;")
        else:
            print("  2. normal Q-Q: dots on the line mean the residuals follow a bell curve;")
        print("  3. scale-location: a flat line means the spread is the same everywhere;")
        print("  4. residuals against leverage: rows beyond the dashed lines (Cook's distance 0.5 and 1) pull "
              "the model strongly.")
        further = None
        if model["kind"] == "lm":  # statsmodels batch 2 (2.0 to 2.7)
            from .checking_more import regression_checks

            further = regression_checks(model, ordered[0] if timed else None, ordered[3] if timed else None)
            if timed and further["cusum"] is not None:
                print(f'  5. recursive CUSUM (rows in "{ordered[2]}" order): the line should stay between the 95 % '
                      "bounds when the effects stay the same over time (statsmodels recursive_olsresiduals).")
        strong = int(np.sum(numbers["cooks"] > 0.5))
        if strong:
            print(f"Note: {strong} row{'s have' if strong != 1 else ' has'} a Cook's distance above 0.5; "
                  f'table.show_rows_that_pull_model("{column}", using=...) lists them.')
        if model["kind"] in ("binomial", "poisson", "quasipoisson", "negbin"):
            print("For yes/no and counts the first picture always shows bands (one per outcome value); look at the "
                  "smooth line, which should stay near 0.")
        print("Numbers from statsmodels (OLSInfluence or GLMInfluence); the smooth lines are LOWESS, as R "
              "panel.smooth. Pictures help judge a model better than tests of the residuals.")
        # S3a-3: tests of equal spread as notes (numbers); a calibration picture, Hosmer-Lemeshow and Brier (yes/no)
        from .checking_more import calibration, spread_tests

        charts, more = [a, b, c, d], {}
        if model["kind"] == "lm":
            more = spread_tests(model, numbers)
            from .checking_more import cusum_chart, print_regression_checks

            print_regression_checks(further, ordered[2] if timed else None)
            more["further"] = further
            if timed and further["cusum"] is not None:
                charts.append(cusum_chart(further, ordered[2], ordered[1]))
        elif model["kind"] == "binomial":
            picture, more = calibration(model)
            charts.append(picture)
            from .checking_more import box_tidwell

            more["box_tidwell"] = box_tidwell(model)  # book gaps, batch A (F9)
        vif = self._vif_table(model)
        page = put_in_rows_and_columns(*charts, per_row=2)
        page._check_numbers = dict(numbers, theoretical=qq["theoretical"], ordered=qq["ordered"], slope=qq["slope"],
                                   intercept=qq["intercept"], vif=vif, **more)
        return page

    @staticmethod
    def _vif_table(model):
        """How strongly each column is linked with the others: variance inflation factors as R car::vif().
        statsmodels variance_inflation_factor for least squares with one model column per column (the same
        numbers); R car::vif() itself for group columns with 3 or more groups (generalised VIF) and for GLMs
        (car uses the model's own covariance there). Gives back {column: (vif, df, vif ** (1 / (2 df)))}."""
        terms = model["terms"]
        if len(terms) < 2:
            return {}
        if any(len(term) > 1 for term in terms):
            print("Variance inflation factors are not given for a model with interactions: an interaction is linked "
                  "with its own columns by design (R car::vif() warns the same).")
            return {}
        one_column = all(len(model["parts_of"][j]) == 1 for j in range(1, model["X"].shape[1])) and             model["X"].shape[1] - 1 == len(terms)
        if model["kind"] == "lm" and one_column:
            from statsmodels.stats.outliers_influence import variance_inflation_factor

            values = {term[0]: (float(variance_inflation_factor(model["X"], j + 1)), 1.0, None)
                      for j, term in enumerate(terms)}
            how = "statsmodels variance_inflation_factor, as R car::vif()"
        else:
            from .._r import RMissing
            from .models_r import vif_r

            try:
                out = vif_r(model)
            except RMissing:
                print("Note: the variance inflation factors of this model come from R car::vif() (needs R: pip install "
                      '"simplydata[r]"); left out here.')
                return {}
            values = {name: (float(v), float(df), float(adj) if df > 1 else None)
                      for name, v, df, adj in zip(out["names"], np.atleast_1d(out["vif"]), np.atleast_1d(out["df"]),
                                                  np.atleast_1d(out["adj"]))}
            how = "R car::vif() itself"
        parts = []
        for name, (v, df, adj) in values.items():
            extra = f" (generalised, {_whole(df)} df; {_num(adj)} on the scale of one column)" if adj is not None else ""
            parts.append(f'"{name}" {_num(v)}{extra}')
        print(f"How strongly each column is linked with the others (variance inflation factor, {how}): "
              f"{_list_words(parts)}. Above 5 a column's effect is hard to tell apart from the others'.")
        return values

    def _check_gee_picture(self, model, pieces, grouped_by):
        """check_model_of(effects="for the whole population") (follow-ups 2026-12-03): R geepack plot.geeglm(), the
        Pearson residuals against the fitted values with a LOWESS line, from statsmodels GEE (resid_pearson,
        fittedvalues)."""
        import pandas as pd

        from ..chart import chart as make_chart
        from ..words.layout import put_in_rows_and_columns

        fit = model["fit"]
        fitted, residual = np.asarray(fit["fitted"], dtype=float), np.asarray(fit["pearson"], dtype=float)
        frame = pd.DataFrame({"fitted value": fitted, "Pearson residual": residual})
        chart = (make_chart(frame).draw_dots(x="fitted value", y="Pearson residual").draw_smooth_line()
                 .draw_line_at_y(0).write_title_on_top("Pearson residuals against fitted values"))
        groups = len(set(model["groups"].tolist()))
        print(f'Checking the GEE of "{model["column"]}" ({model["n"]} rows, {groups} groups in "{grouped_by}") in 1 '
              f"picture, as R plot(m) for m <- {model_call(model, pieces, grouped_by)}:")
        print("  1. Pearson residuals against fitted values: an even band around 0, with no curve, means the form "
              "fits.")
        print("Numbers from statsmodels GEE (resid_pearson, fittedvalues); the smooth line is LOWESS, as R geepack "
              "plot.geeglm(). GEE has no likelihood and no influence measures for rows that belong together, so the "
              'Q-Q and leverage pictures are for the mixed model (the default effects="for the average group").')
        page = put_in_rows_and_columns(chart, per_row=1)
        page._check_numbers = dict(fitted=fitted, residual=residual)
        return page

    def _check_mixed_pictures(self, model, pieces, grouped_by):
        """The pictures for a mixed model: R plot(m) (residuals against fitted values), qqnorm() of the
        scaled residuals, scale-location, and qqnorm() of each group's own starting level (ranef)."""
        import pandas as pd

        from ..chart import chart as make_chart
        from ..words.layout import put_in_rows_and_columns

        fit, column, glmm = model["fit"], model["column"], model["kind"] == "glmm"
        if glmm:  # R residuals(m, type = "pearson") from lme4::glmer, against fitted(m) (the chance or count)
            residual = scaled = np.asarray(fit["pearson"], dtype=float)
            resid_name, scaled_name = "Pearson residual", "root of |Pearson residual|"
        else:  # R resid(m) and resid(m, scaled = TRUE): divided by the residual standard deviation
            residual = model["y"] - fit["fitted"]
            scaled = residual / math.sqrt(fit["within"])
            resid_name, scaled_name = "residual", "root of |scaled residual|"
        fitted = np.asarray(fit["fitted"], dtype=float)
        frame = pd.DataFrame({"fitted value": fitted, resid_name: residual, scaled_name: np.sqrt(np.abs(scaled))})
        charts = [make_chart(frame).draw_dots(x="fitted value", y=resid_name).draw_smooth_line().draw_line_at_y(0)
                  .write_title_on_top("Residuals against fitted values")]
        numbers = dict(fitted=fitted, residual=residual, scaled=scaled, ranef=np.asarray(fit["ranef"]),
                       ranef_groups=list(fit["ranef_groups"]))
        if not glmm:
            qq = self._qq(scaled)
            charts.append(self._qq_chart(qq, "scaled residual", "Normal Q-Q of the residuals"))
            numbers["residual_qq"] = qq
        charts.append(make_chart(frame).draw_dots(x="fitted value", y=scaled_name).draw_smooth_line().write_title_on_top("Scale-location"))
        levels = self._qq(numbers["ranef"])
        numbers["group_qq"] = levels
        charts.append(self._qq_chart(levels, "group's own level", f'Normal Q-Q of the "{grouped_by}" levels'))
        inner = (model.get("grouping") or {}).get("inner")
        if inner:  # groups inside groups: the inner groups' own levels too, R qqnorm(ranef(m)$`inner:outer`)
            numbers["inner_ranef"] = np.asarray(fit["inner_ranef"], dtype=float)
            numbers["inner_ranef_groups"] = list(fit["inner_ranef_groups"])
            numbers["inner_qq"] = self._qq(numbers["inner_ranef"])
            charts.append(self._qq_chart(numbers["inner_qq"], "group's own level",
                                         f'Normal Q-Q of the "{inner}" levels inside "{grouped_by}"'))
        groups = len(numbers["ranef_groups"])
        print(f'Checking the mixed model of "{column}" ({model["n"]} rows, {groups} groups in "{grouped_by}") in '
              f"{len(charts)} pictures, for m <- {model_call(model, pieces, grouped_by)}:")
        print("  1. residuals against fitted values (R plot(m)): an even band around 0, with no curve, means the form "
              "fits;")
        number = 2
        if not glmm:
            print("  2. normal Q-Q of the residuals (R qqnorm(resid(m, scaled = TRUE))): dots on the line mean the "
                  "residuals follow a bell curve;")
            number = 3
        print(f"  {number}. scale-location: a flat line means the spread is the same everywhere;")
        print(f"  {number + 1}. normal Q-Q of each group's own starting level (R qqnorm(ranef(m)${_r_name(grouped_by)}"
              "[, 1])): dots on the line mean the groups' levels follow a bell curve, as the model assumes" +
              (";" if inner else "."))
        if inner:
            print(f'  {number + 2}. the same for each "{inner}" group inside its "{grouped_by}" (R qqnorm(ranef(m)$'
                  f"`{_r_name(inner)}:{_r_name(grouped_by)}`[, 1])).")
        if glmm:
            print("Note: for yes/no and counts a Q-Q picture of the residuals says little, so it is left out; the first "
                  "picture shows bands (one per outcome value): look at the smooth line, which should stay near 0.")
        how = ("R lme4::glmer() (residuals(m, type = \"pearson\"), fitted(), ranef())" if glmm else
               "statsmodels MixedLM (residuals, fitted values with each group's own level, and the levels "
               "themselves, as R resid(), fitted() and ranef())")
        print(f"Numbers from {how}; the smooth lines are LOWESS, as R panel.smooth. "
              f'table.show_rows_that_pull_model(..., grouped_by="{grouped_by}") shows the groups that pull the model.')
        page = put_in_rows_and_columns(*charts, per_row=2)
        page._check_numbers = numbers
        return page

    # ------------------------------------------------------------------ show_rows_that_pull_model
    @friendly
    def show_rows_that_pull_model(self: _Same, column=None, using=None, outcome="numbers", grouped_by=None,
                                  show=None) -> _Same:
        """Show the rows that change a model from explain() the most (the table does not change).

        table = sdata.get_example("school")
        table.show_rows_that_pull_model("marks", using=["hours", "breakfast"])
        Each row's Cook's distance says how much all the model's effects would move without
        that row; rows above 4 / (number of rows), the usual rule of thumb, are shown, the
        biggest first, with their leverage (how unusual the row's values in using= are) and
        their studentised residual (how far the row is from the model). Numbers from
        statsmodels OLSInfluence (GLMInfluence for outcome="yes or no", the count outcomes and
        "positive numbers"), as R cooks.distance(), hatvalues() and rstudent(). Each row is shown
        with its number in the whole table, so remove_rows_by_position() can follow, but only
        remove a row for a reason (a mistake in the data), and say so in the report.
        With grouped_by= (a mixed model) whole groups are checked instead: each group is left
        out in turn and the model refitted, R lme4 influence(m, groups =) and cooks.distance()
        (needs R).
        Gives back a table of the rows found (row, Cook's distance, leverage, residual), or with
        grouped_by= of the groups found (group, rows, Cook's distance), the biggest first, so
        found = table.show_rows_that_pull_model(...) can be kept, saved or sorted.
        show="all measures" gives every row (not only those found), in table order, with three more
        measures of pull: "pull on <effect>" for each effect (DFBETAS: how far that effect would move
        without the row, in its standard errors), "pull on own prediction" (DFFITS: how far the row's own
        predicted value would move) and "pull on errors" (the covariance ratio: above 1 the row makes the
        standard errors smaller, below 1 bigger). The printout counts the rows beyond the usual cut-offs
        (|DFBETAS| above 2 / sqrt(n), |DFFITS| above 2 * sqrt(p / n), |covariance ratio - 1| above 3 * p / n,
        with p the number of effects). Numbers from statsmodels OLSInfluence (dfbetas, dffits, cov_ratio) for
        outcome="numbers", as R dfbetas(), dffits() and covratio(); for the other outcomes from R
        influence.measures() of the same glm (statsmodels' GLMInfluence has no covariance ratio; needs R).
        """
        step = "show_rows_that_pull_model"
        if show is not None:
            self._check_choice(step, "show", show, ("all measures",))
        self._check_kind(step, outcome)
        grouped_by, inner = self._groups_inside(step, grouped_by)
        if show is not None and grouped_by is not None:
            raise SimplydataError('show="all measures" gives DFBETAS, DFFITS and the covariance ratio, which are '
                                  "measures of one row at a time; with grouped_by= whole groups are checked. Leave "
                                  f'out show= to see the groups that pull the model:\n  table.{step}("{column}", '
                                  f'using={using!r}, grouped_by={grouped_by!r})'.replace("'", '"'))
        model, pieces = self._one_model(step, column, using, outcome, grouped_by, inner=inner)
        if grouped_by is not None:
            return self._groups_that_pull(model, pieces, grouped_by)
        if show == "all measures":
            return self._all_pull_measures(model, column)
        numbers = self._pull_numbers(model)
        positions = np.flatnonzero(model["keep"])
        n, cooks = model["n"], numbers["cooks"]
        limit = 4 / n
        order = [int(i) for i in np.argsort(-cooks, kind="stable") if cooks[i] > limit]
        lm = numbers["studentised"] is not None
        residual_name = "studentised residual" if lm else "standardised residual"
        residuals = numbers["studentised"] if lm else numbers["pearson"]
        print(f"Found {len(order)} of {n} rows with a Cook's distance above 4 / {n} = {_num(limit)}:")
        shown = order[:10]
        for i in shown:
            values = ", ".join(f"{v} {self._cell_words(model['data'][v][i])}" for v in model["variables"])
            y = self._frame[column][int(positions[i])]
            print(f"  row {positions[i]}: {column} {self._cell_words(y)}, {values}: Cook's distance "
                  f"{_num(cooks[i])}, leverage {_num(numbers['hat'][i])}, {residual_name} {_num(residuals[i])}")
        if len(order) > len(shown):
            print(f"  ... and {len(order) - len(shown)} more rows above {_num(limit)}.")
        big = int(np.sum(cooks > 1))
        if big:
            print(f"{big} row{'s pull' if big != 1 else ' pulls'} very strongly (Cook's distance above 1): fit the "
                  "model with and without them and report both.")
        elif not order:
            print("No row pulls the model much.")
        print(f"Leverage: how unusual a row's values in using= are (the average is {_num(model['X'].shape[1] / n)}). "
              f"{residual_name.capitalize()}: how far the row lies from the model, in standard errors (beyond 2 or "
              "3 is unusual).")
        how = "OLSInfluence" if lm else "GLMInfluence"
        what = "cooks.distance(), hatvalues() and rstudent()" if lm else \
            'cooks.distance(), hatvalues() and rstandard(type = "pearson")'
        print(f"Method: statsmodels {how}, as R {what}. The row numbers count from 0 in the whole table, as in Python; remove a "
              "row only for a reason (a mistake in the data), and say so.")
        print(f"Gives back a table of the {len(order)} row{'s' if len(order) != 1 else ''} found, the biggest first.")
        data = {"row": [int(positions[i]) for i in order],
                "Cook's distance": [float(cooks[i]) for i in order],
                "leverage": [float(numbers["hat"][i]) for i in order],
                residual_name: [float(residuals[i]) for i in order]}
        return self._pull_table(data, {"row": nw.Int64})

    def _all_pull_measures(self, model, column):
        """show_rows_that_pull_model(show="all measures"): every row with DFBETAS, DFFITS and the covariance ratio,
        from statsmodels OLSInfluence (least squares) or R influence.measures() of the same glm (the others)."""
        numbers = self._pull_numbers(model)
        positions = np.flatnonzero(model["keep"])
        n, p = model["n"], model["X"].shape[1]
        lm = numbers["studentised"] is not None
        residual_name = "studentised residual" if lm else "standardised residual"
        residuals = numbers["studentised"] if lm else numbers["pearson"]
        if lm:
            influence = self._statsmodels_fit(model).get_influence()
            betas = np.asarray(influence.dfbetas, dtype=float)
            fits = np.asarray(influence.dffits[0], dtype=float)
            ratio = np.asarray(influence.cov_ratio, dtype=float)
            how = "statsmodels OLSInfluence (dfbetas, dffits, cov_ratio), as R dfbetas(), dffits() and covratio()"
        else:
            from .models_r import influence_measures

            found = influence_measures(model)
            betas = np.asarray(found["betas"], dtype=float).reshape(n, p)
            fits = np.asarray(found["fits"], dtype=float)
            ratio = np.asarray(found["ratio"], dtype=float)
            how = ("R influence.measures() of the same glm, refitted in R on the same model columns (statsmodels' "
                   "GLMInfluence has no covariance ratio)")
        beta_cut, fit_cut, ratio_cut = 2 / math.sqrt(n), 2 * math.sqrt(p / n), 3 * p / n
        over_beta = int(np.sum(np.any(np.abs(betas) > beta_cut, axis=1)))
        over_fit = int(np.sum(np.abs(fits) > fit_cut))
        over_ratio = int(np.sum(np.abs(ratio - 1) > ratio_cut))
        print(f'Every row of the model of "{column}" ({n} rows, {p} effects) with three more measures of how much it '
              "pulls the model:")
        print(f"  pull on <effect> (DFBETAS): how far each effect would move without the row, in its standard errors; "
              f"{over_beta} row{'s are' if over_beta != 1 else ' is'} above the usual cut-off 2 / sqrt({n}) = "
              f"{_num(beta_cut)} for at least one effect;")
        print(f"  pull on own prediction (DFFITS): how far the row's own predicted value would move without it; "
              f"{over_fit} row{'s are' if over_fit != 1 else ' is'} above 2 * sqrt({p} / {n}) = {_num(fit_cut)};")
        print(f"  pull on errors (covariance ratio): above 1 the row makes the standard errors smaller, below 1 "
              f"bigger; {over_ratio} row{'s are' if over_ratio != 1 else ' is'} further from 1 than 3 * {p} / {n} = "
              f"{_num(ratio_cut)}.")
        print("Cut-offs are rules of thumb (Belsley, Kuh and Welsch 1980) that flag rows to look at, not rows to "
              "remove: remove a row only for a reason (a mistake in the data), and say so.")
        print(f"Method: {how}; Cook's distance, leverage and the {residual_name} as without show=. The row numbers "
              "count from 0 in the whole table.")
        print(f"Gives back a table of all {n} rows, in table order.")
        data = {"row": [int(i) for i in positions], "Cook's distance": [float(v) for v in numbers["cooks"]],
                "leverage": [float(v) for v in numbers["hat"]], residual_name: [float(v) for v in residuals]}
        for j, label in enumerate(model["labels"]):
            data[f"pull on {label}"] = [float(v) for v in betas[:, j]]
        data["pull on own prediction"] = [float(v) for v in fits]
        data["pull on errors"] = [float(v) for v in ratio]
        return self._pull_table(data, {"row": nw.Int64})

    def _groups_that_pull(self, model, pieces, grouped_by):
        """show_rows_that_pull_model(grouped_by=): Cook's distance of each whole group, R lme4 influence()."""
        from .models_r import group_influence

        out = group_influence(model)
        groups = [str(g) for g in np.atleast_1d(out["group"])]
        cooks = np.atleast_1d(out["cooks"]).astype(float)
        k = len(groups)
        limit = 4 / k
        order = [int(i) for i in np.argsort(-cooks, kind="stable") if cooks[i] > limit]
        sizes = {g: int(np.sum(model["groups"] == g)) for g in groups}
        print(f'Found {len(order)} of {k} groups in "{grouped_by}" with a Cook\'s distance above 4 / {k} = '
              f"{_num(limit)}:")
        for i in order[:10]:
            print(f"  {groups[i]} ({sizes[groups[i]]} rows): Cook's distance {_num(cooks[i])}")
        if len(order) > 10:
            print(f"  ... and {len(order) - 10} more groups above {_num(limit)}.")
        big = int(np.sum(cooks > 1))
        if big:
            print(f"{big} group{'s pull' if big != 1 else ' pulls'} very strongly (Cook's distance above 1): fit the "
                  "model with and without them and report both.")
        elif not order:
            top = int(np.argmax(cooks))
            print(f"No group pulls the model much (the largest: {groups[top]}, {_num(cooks[top])}).")
        print(f"Method: each group left out in turn and the model refitted, R lme4 influence(m, groups = "
              f'"{grouped_by}") and cooks.distance(), for m <- {model_call(model, pieces, grouped_by)}. With '
              "grouped_by= whole groups are checked, since the rows of a group belong together.")
        print(f"Gives back a table of the {len(order)} group{'s' if len(order) != 1 else ''} found, the biggest first.")
        data = {grouped_by: [groups[i] for i in order], "rows": [sizes[groups[i]] for i in order],
                "Cook's distance": [float(cooks[i]) for i in order]}
        return self._pull_table(data, {grouped_by: nw.String, "rows": nw.Int64})

    def _pull_table(self, data, whole):
        """The table show_rows_that_pull_model() gives back (also when no row is found: the columns stay)."""
        schema = {name: whole.get(name, nw.Float64) for name in data}
        frame = nw.from_dict(data, schema=schema, backend=self._frame.implementation)
        return self._new_table(frame)

    def _pull_numbers(self, model):
        return self._influence(model, self._statsmodels_fit(model))

    @staticmethod
    def _cell_words(value):
        if isinstance(value, (int, float, np.integer, np.floating)) and not isinstance(value, bool):
            return _num(value)
        return f'"{_label(value)}"'

    # ------------------------------------------------------------------ compare_models
    def _likelihood(self, model, fit_more=None):
        """(log-likelihood, values estimated) as R logLik() gives them, or (None, None) for quasi-Poisson,
        which has no likelihood. Mixed models are refitted by maximum likelihood, as R anova() does."""
        import statsmodels.api as sm

        kind, fit, p = model["kind"], model.get("fit"), model["X"].shape[1]
        if kind == "quasipoisson":
            return None, None
        if kind == "lm":
            return float(self._statsmodels_fit(model).llf), p + 1  # sigma counts, as R logLik()
        if kind == "glmm" and (model.get("grouping") or {}).get("inner"):
            return float(fit["loglik"]), p + 2  # two variances, as R logLik() of glmer((1 | g/h))
        if kind in ("binomial", "poisson", "negbin", "glmm"):
            return float(fit["loglik"]), p + (1 if kind in ("negbin", "glmm") else 0)
        if kind == "gamma":
            # as R logLik() of a Gamma glm: the dispersion taken as deviance / n, plus one value for it
            mu = np.asarray(fit["fitted"], dtype=float)
            llf = sm.families.Gamma(link=sm.families.links.Log()).loglike(model["y"], mu,
                                                                          scale=fit["deviance"] / model["n"])
            return float(llf), p + 1
        if kind == "mixed" and (model.get("grouping") or {}).get("inner"):
            from .models import _nested_mixed

            refit = _nested_mixed(model["X"], model["y"], model["groups"], model["grouping"]["inner_groups"],
                                  reml=False)
            return refit["loglik"], p + 3  # the three variances count, as R logLik()
        if kind == "mixed":
            from statsmodels.regression.mixed_linear_model import MixedLM

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = MixedLM(model["y"], model["X"], groups=model["groups"]).fit(
                    reml=False, method=["powell", "lbfgs"])
            return float(result.llf), p + 2  # the two variances count, as R logLik()
        # ordered groups, groups, shares, many zeros: the package's own log-likelihood and AIC
        return float(fit_more["loglik"]), int(round((fit_more["aic"] + 2 * fit_more["loglik"]) / 2))

    @friendly
    def compare_models(self, column=None, using=None, against=None, outcome="numbers", grouped_by=None,
                       in_order=None, check_on_left_out_rows=False, with_seed=1, test_method=None,
                       effects="for the average group"):
        """Does a bigger model explain the column better than a smaller one?

        table = sdata.get_example("school")
        table.compare_models("marks", using=["hours"], against=["hours", "breakfast"])
        Fits both models on the same rows (those with a value in every column of either model).
        When one model holds every column of the other (nested models), it tests whether the
        extra columns help, as R anova(m0, m1): an F test for outcome="numbers" (statsmodels
        compare_f_test), "counts (overdispersed)" and "positive numbers" (R anova(test = "F")),
        and a likelihood-ratio test for the other outcomes. With grouped_by= both mixed models are
        fitted by maximum likelihood for the test, as R anova() refits lme4 models (also with
        grouped_by=["school", "class"], groups inside groups). It also prints
        AIC and BIC for each model (smaller is better; a difference under about 2 means little).
        Gives back a table with one row per model and one for the test.
        using=[["hours"], ["hours", "breakfast"], ["hours * breakfast"]] (a list of models) compares
        several models by AICc (AIC corrected for few rows) with Akaike weights, as R
        AICcmodavg::aictab(). check_on_left_out_rows=True checks each model on rows it did not see:
        the rows are split into 10 parts at random (with_seed=1), each left out once and predicted
        by a model fitted to the rest, R boot::cv.glm(K = 10) (needs R).
        When neither model holds every column of the other (non-nested models), test_method= tests them
        (outcome="numbers"): "j" (the Davidson-MacKinnon J test, statsmodels compare_j), "cox" (the Cox test,
        compare_cox) or "combined model" (does a model with the columns of both do better? statsmodels
        compare_encompassing), each as R lmtest jtest(), coxtest() and encomptest(). Each test is run both ways:
        does the against= model add to the using= model, and does the using= model add to the against= model.
          table.compare_models("marks", using=["hours"], against=["sleep"], test_method="j")
        effects="for the whole population" with grouped_by= fits both models as GEE (as explain(); within_groups=
        "alike") and tests the extra columns with the generalised score test of statsmodels
        GEE.compare_score_test(); GEE has no likelihood, so there is no AIC or BIC:
          table.compare_models("marks", using=["hours"], against=["hours", "breakfast"], grouped_by="school",
                               effects="for the whole population")
        """
        from scipy import stats
        import statsmodels.tools.eval_measures as measures

        step = "compare_models"
        example = ('with sdata.get_example("school"): table.compare_models("marks", using=["hours"], '
                   'against=["hours", "breakfast"])')
        self._check_kind(step, outcome, AVERAGE_OUTCOMES)
        # S3a-3 (checking and comparing): several models (AICc) and checks on left-out rows (checking_more.py)
        many = isinstance(using, (list, tuple)) and bool(using) and all(isinstance(u, (list, tuple)) for u in using)
        if test_method is not None:
            if not isinstance(test_method, str):
                raise SimplydataError(f'test_method= on compare_models() is one of "j", "cox" or "combined model", '
                                      f"not {test_method!r}.")
            test_method = NON_NESTED_SPELLINGS.get(test_method.strip().lower(), test_method.strip().lower())
            self._check_choice(step, "test_method", test_method, tuple(NON_NESTED))
            if many or check_on_left_out_rows is not False or grouped_by is not None or outcome != "numbers":
                raise SimplydataError('test_method= tests two non-nested models of outcome="numbers" (least squares), '
                                      "given as using= and against=, without grouped_by= or check_on_left_out_rows=. "
                                      'For example, table.compare_models("marks", using=["hours"], against=["sleep"], '
                                      'test_method="j")')
        population = bool(self._check_grouping(step, outcome, grouped_by, None, "wald", effects, "alike", [], {},
                                               column=column).get("effects"))
        if population:  # follow-ups 2026-12-03: effects= as on explain(); GEE, statsmodels GEE.compare_score_test()
            one = grouped_by[0] if isinstance(grouped_by, (list, tuple)) else grouped_by
            call = (f'table.compare_models("{column}", using={using!r}, against={against!r}, '
                    f'grouped_by="{one}", effects="for the whole population")').replace("'", '"')
            if many or check_on_left_out_rows is not False:
                raise SimplydataError(
                    'effects="for the whole population" (GEE) compares two models, one inside the other, with the '
                    "score test of statsmodels GEE.compare_score_test(): GEE has no likelihood, so there is no AIC "
                    "for a list of models or a check on left-out rows here.\nFor example, "
                    + (call if not many else f'table.compare_models("{column}", using={list(using[0])!r}, '
                       f'against={list(using[-1])!r}, grouped_by={grouped_by!r}, effects="for the whole '
                       'population")'.replace("'", '"')))
            if isinstance(grouped_by, (list, tuple)) and len(grouped_by) > 1:
                raise SimplydataError(
                    'effects="for the whole population" in compare_models() takes one column in grouped_by= (the '
                    "GEE of explain() with within_groups=\"alike\").\nFor example, " + call)
        if many or check_on_left_out_rows is not False:
            from .checking_more import compare_many

            return compare_many(self, column, using, against, outcome, grouped_by, in_order, check_on_left_out_rows,
                                with_seed)
        if against is None:
            first = list(using) if isinstance(using, (list, tuple)) else [using]
            raise SimplydataError(f"{step}() needs against= with the columns of the other model, or several models as "
                                  f"a list of lists in using=, for example:\n  table.compare_models(\"{column}\", "
                                  f"using=[{first!r}, [...]])\nFor example, {example}")
        grouped_by, inner = self._groups_inside(step, grouped_by)
        first = self._model_parts(step, column, using, outcome, grouped_by, "leave out")
        second = self._model_parts(step, column, against, outcome, grouped_by, "leave out")
        names = list(dict.fromkeys([column] + first[2] + second[2] + ([grouped_by] if grouped_by else [])))
        missing, kinds, raw = {**first[4], **second[4]}, {**first[5], **second[5]}, {**first[3], **second[3]}
        if inner is not None:  # groups inside groups: the inner column, checked as explain() does
            self._model_parts(step, column, using, outcome, inner, "leave out")
            raw[inner], missing[inner], kinds[inner] = self._inner_column(inner)
            names.append(inner)
        keep = ~np.any([missing[nm] for nm in names], axis=0)
        _skipped_note(int((~keep).sum()), names)
        if frozenset(frozenset(t) for t in first[0]) == frozenset(frozenset(t) for t in second[0]):
            raise SimplydataError("using= and against= give the same model; give against= the columns of the other "
                                  f"model.\nFor example, {example}")
        if outcome not in MORE_OUTCOMES and in_order is not None:
            raise SimplydataError('in_order= gives the order of the groups for outcome="ordered groups".')
        models = []
        for terms, pieces, variables in ((first[0], first[1], first[2]), (second[0], second[1], second[2])):
            fit_more = None
            if outcome in MORE_OUTCOMES:
                from . import models_more

                model = self._more_model(step, column, outcome, terms, variables, raw, kinds, keep, in_order)
                fit_more = {"ordered": models_more.fit_ordered, "multinom": models_more.fit_groups,
                            "shares": models_more.fit_shares, "zeros": models_more.fit_zeros}[model["kind"]](
                    model["X"], model["y"])
            elif population:  # GEE has no likelihood (as R geepack): no AIC or BIC
                model = self._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep,
                                        grouping={"effects": "for the whole population", "corr": "exchangeable"})
                models.append((model, pieces, None, None))
                continue
            else:
                model = self._fit_model(step, column, outcome, grouped_by, terms, variables, raw, kinds, keep,
                                        grouping={"inner": inner} if inner is not None else None)
            llf, k = self._likelihood(model, fit_more)
            models.append((model, pieces, llf, k))
        sets = [{frozenset(t) for t in m[0]["terms"]} for m in models]
        nested = sets[0] < sets[1] or sets[1] < sets[0]
        small, big = (models[0], models[1]) if len(sets[0]) <= len(sets[1]) else (models[1], models[0])
        n = small[0]["n"]
        rows = []
        where = f' in "{grouped_by}" groups' if grouped_by is not None else ""
        if inner is not None:
            where = f' in "{inner}" groups inside "{grouped_by}" groups'
        print(f'Comparing two models of "{column}" on the same {n} rows{where}:')
        for label, (model, pieces, llf, k) in (("using=", models[0]), ("against=", models[1])):
            formula = f"{_r_name(column)} ~ " + " + ".join(pieces)
            if llf is None:
                print(f"  {label} {formula}")
                rows.append({"term": f"{label} {formula}"})
                continue
            aic, bic = float(measures.aic(llf, n, k)), float(measures.bic(llf, n, k))
            print(f"  {label} {formula}: AIC = {_num(aic)}, BIC = {_num(bic)} ({k} values estimated)")
            rows.append({"term": f"{label} {formula}", "AIC": aic, "BIC": bic, "values estimated": float(k),
                         "log-likelihood": llf})
        if models[0][2] is not None:
            better = 0 if rows[0]["AIC"] <= rows[1]["AIC"] else 1
            gap = abs(rows[0]["AIC"] - rows[1]["AIC"])
            close = "; a difference under 2 means the two fit about equally well" if gap < 2 else ""
            print(f"Lower AIC: the {('using=', 'against=')[better]} model (by {_num(gap)}{close}).")
            if grouped_by is not None:
                print("AIC and BIC of the mixed models come from maximum-likelihood fits, as R anova() gives them.")
        elif population:
            print("GEE has no likelihood, so there is no AIC or BIC (as R geepack); the score test below compares the "
                  "models.")
        else:
            print("Quasi-Poisson has no likelihood, so there is no AIC or BIC (as R); the F test below compares the "
                  "models.")
        aic_words = "AIC and BIC as R AIC() and BIC()" if models[0][2] is not None else "no AIC (as R)"
        if not nested and test_method is not None:
            rows += self._non_nested_tests(models[0][0], models[1][0], test_method)
            print(f"Method: both models fitted as {model_call(models[0][0], models[0][1], grouped_by)} and the other; "
                  f"{aic_words}.")
            return self._rows_table(rows)
        if test_method is not None:
            raise SimplydataError("test_method= tests models where neither holds every column of the other; here one "
                                  "model holds every column of the other, so leave out test_method= for the F test "
                                  "or likelihood-ratio test of the extra columns.")
        if not nested and population:
            both = list(dict.fromkeys(v for m in models for v in m[0]["variables"]))
            raise SimplydataError(
                "Neither model holds every column of the other. GEE has no likelihood, so there is no AIC to compare "
                "them by, and the score test of statsmodels GEE.compare_score_test() needs one model inside the other: "
                "compare each with the model that holds the columns of both.\nFor example, "
                + f'table.compare_models("{column}", using={list(models[0][0]["variables"])!r}, against={both!r}, '
                  f'grouped_by="{grouped_by}", effects="for the whole population")'.replace("'", '"'))
        if not nested:
            print("Note: neither model holds every column of the other, so there is no test between them; compare "
                  "their AIC (smaller is better).")
            if outcome == "numbers" and grouped_by is None:
                print('To test them, test_method="j" (J test), "cox" (Cox test) or "combined model" (a model with '
                      "the columns of both): statsmodels, as R lmtest.")
            print(f"Method: both models fitted as {model_call(models[0][0], models[0][1], grouped_by)} and the other; "
                  f"{aic_words}.")
            return self._rows_table(rows)
        added = [t for t in big[0]["terms"] if frozenset(t) not in {frozenset(s) for s in small[0]["terms"]}]
        extra = ("Does " if len(added) == 1 else "Do ") + _list_words(_quoted(" : ".join(t)) for t in added)
        kind = big[0]["kind"]
        df = float(big[0]["X"].shape[1] - small[0]["X"].shape[1])
        if kind == "gee":
            found = _gee_score_test(small[0], big[0])
            chi, df, p = float(found["statistic"]), float(found["df"]), float(found["p-value"])
            print(f"{extra} help? Generalised score test (chi-square = {_num(chi)}, df = {_whole(df)}): "
                  f"{_p_clause(p, HELP_NONE)}.")
            test = {"statistic name": "chi-square", "statistic": chi, "degrees of freedom": df, "p-value": p}
            how = ("the generalised score test of statsmodels GEE.compare_score_test() (robust, Guo and Pan 2002), "
                   "the smaller model fitted and the bigger one scored at it")
        elif kind == "lm":
            f, p, df = self._statsmodels_fit(big[0]).compare_f_test(self._statsmodels_fit(small[0]))
            df2 = float(big[0]["fit"]["df"])
            print(f"{extra} help? F test (F = {_num(f)}, df = {_whole(df)} and {_whole(df2)}): "
                  f"{_p_clause(p, HELP_NONE)}.")
            test = {"statistic name": "F", "statistic": float(f), "degrees of freedom": float(df), "p-value": float(p)}
            how = "an F test, as R anova(m0, m1) (statsmodels compare_f_test)"
        elif kind in ("quasipoisson", "gamma"):
            # as R anova(m0, m1, test = "F"): the change in deviance per extra value over the bigger model's
            # (Pearson) dispersion
            change = small[0]["fit"]["deviance"] - big[0]["fit"]["deviance"]
            df2 = float(big[0]["fit"]["df"])
            f = change / df / big[0]["fit"]["dispersion"]
            p = float(stats.f.sf(f, df, df2))
            print(f"{extra} help? F test (F = {_num(f)}, df = {_whole(df)} and {_whole(df2)}): "
                  f"{_p_clause(p, HELP_NONE)}.")
            test = {"statistic name": "F", "statistic": float(f), "degrees of freedom": df, "p-value": p}
            how = 'an F test on the change in deviance, as R anova(m0, m1, test = "F")'
        else:
            if kind in ("binomial", "poisson"):
                chi = float(small[0]["fit"]["deviance"] - big[0]["fit"]["deviance"])
                how = 'a likelihood-ratio test, as R anova(m0, m1, test = "Chisq") (the change in deviance)'
            else:
                chi = float(2 * (big[2] - small[2]))
                df = float(big[3] - small[3])  # the values estimated (two parts or one per group: more than X)
                how = {"negbin": "a likelihood-ratio test, as R anova(m0, m1) for MASS::glm.nb models (theta found "
                                 "again for each)",
                       "mixed": "a likelihood-ratio test of the two models fitted by maximum likelihood (statsmodels "
                                "MixedLM), as R anova(m0, m1) refits lme4 models",
                       "glmm": "a likelihood-ratio test, as R anova(m0, m1) for lme4::glmer models",
                       "ordered": "a likelihood-ratio test, as R anova(m0, m1) for MASS::polr models",
                       "multinom": "a likelihood-ratio test, as R anova(m0, m1) for nnet::multinom models",
                       }.get(kind, "a likelihood-ratio test, as R lmtest::lrtest(m0, m1)")
            p = float(stats.chi2.sf(chi, df))
            print(f"{extra} help? Likelihood-ratio test (chi-square = {_num(chi)}, df = {_whole(df)}): "
                  f"{_p_clause(p, HELP_NONE)}.")
            test = {"statistic name": "chi-square", "statistic": chi, "degrees of freedom": df, "p-value": p}
        rows.append({"term": "test: the bigger model against the smaller", **test})
        print(f"Method: both models fitted as {model_call(big[0], big[1], grouped_by)} and the smaller one, then {how}; "
              f"{aic_words}.")
        if test["p-value"] >= 0.05:
            print("A large p-value does not show that the extra columns do nothing, only that the data cannot tell.")
        return self._rows_table(rows)
