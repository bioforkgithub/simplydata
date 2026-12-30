"""Cause and effect from observational data (phase S3d-2): compare_balanced_groups_of.

table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ", "race"]) makes two
groups alike in the columns of allowing_for= (by weighting or by matching on the propensity score, the chance of
being in a group given those columns), shows how alike they became (the balance table), and then compares the
outcome. Every number comes from R WeightIt, MatchIt and cobalt (table/causal_r.py has the calls). simplydata checks
the columns, counts the rows outside the overlap of the scores, words the answer and always prints what the answer
rests on.
"""

from __future__ import annotations

import re

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, friendly
from .stat_tests import _label, _labels_apart, _list_words
from .summaries import _p_sentence

EXACT = "matching on same values"  # book gaps, batch E3 (AD02): R MatchIt method = "exact"
METHODS = ("weighting", "matching", EXACT)
EXACT_MOST_VALUES = 10  # a number column with more values than this makes exact matches rare
SHOW = ("balance", "propensity scores")
GUIDE = 0.1  # the usual guide for a standardised difference (Austin 2009)
# fix batch "silent wrong answers 2": the balance table standardises yes/no columns too, where cobalt's own default
# (binary = "raw") gives them as raw differences in proportion; the method line says so
BALANCE_FROM = ('balance from R cobalt::bal.tab(binary = "std"), so yes/no columns and the values of text columns '
                'are standardised too (the default of cobalt, binary = "raw", gives them as raw differences in '
                'proportion)')
BIG_WEIGHT = 20  # a weight above this gets a note (extreme weights)
EXAMPLE = ('table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ", "race", '
           '"married", "nodegree", "re74", "re75"])   (with sdata.get_example("job_training"))')
ASSUMPTIONS = ("This is the effect of {g} only if nothing that was not measured affects both {g} and {y} (the columns "
               "of allowing_for= are all that matter), every row could have been in either group (the scores "
               "overlap), and the propensity model is right. Balancing cannot make up for a column that was not "
               "measured.")

EXACT_ASSUMPTIONS = ("This is the effect of {g} only if nothing that was not measured affects both {g} and {y} (the "
                     "columns of allowing_for= are all that matter). Matching on same values needs no propensity model, "
                     "but it can only compare rows that share all those values. Balancing cannot make up for a column "
                     "that was not measured.")


def _num(x) -> str:
    from .risk_words import _num as num

    return num(x)


def _score(x) -> str:
    """A propensity score for the overlap line. A score from logistic regression lies strictly between 0 and 1, so
    one that would round to 0 or 1 is said as "below 0.001" or "above 0.999", never as 0 or 1 (the statistics book,
    chapter 20, found a score of 1.2e-10 printed as 0)."""
    x = float(x)
    if 0 <= x < 0.001:
        return "below 0.001"
    if 0.999 < x <= 1:
        return "above 0.999"
    return _num(x)


def _difference(x) -> str:
    """A standardised difference of the balance table, to 3 decimals. A difference that rounds to 0 is printed as
    0.000, never as -0.000 (the statistics book, chapter 20, found exact matching on groups made with
    add_group_column printing -0.000 for a difference of about -1e-17)."""
    text = f"{float(x):6.3f}"
    return f"{0.0:6.3f}" if float(text) == 0 else text


def _read_choice(step, option, value, choices, spellings=None):
    text = value.strip().lower() if isinstance(value, str) else value
    text = (spellings or {}).get(text, text)
    if text not in choices:
        quoted = [f'"{c}"' for c in choices]
        raise SimplydataError(f"{option}= takes {', '.join(quoted[:-1])} or {quoted[-1]}.\n"
                              f"For example, {EXAMPLE}")
    return text


class CausalWords:
    # ------------------------------------------------------------------ compare_balanced_groups_of
    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in", "caliper": "match_within",
                       "estimand": "effect_for"})
    def compare_balanced_groups_of(self, column=None, for_each_group_in=None, allowing_for=None, test_method="weighting",
                                   effect_for=None, against=None, match_within=None, show=None, interval=95,
                                   match_exactly_on=None):
        """Make two groups alike in other columns, then compare them (propensity scores, weighting, matching).

        table = sdata.get_example("job_training")
        table.compare_balanced_groups_of("re78", for_each_group_in="treat", allowing_for=["age", "educ", "race",
        "married", "nodegree", "re74", "re75"])
        In observational data the groups often differ before anything happens (older, sicker ...). Only the
        columns named in allowing_for= are made alike: a difference between the groups that was not measured, or
        not named, can still explain the result. This word
        first models each row's chance of being in a group from the columns of allowing_for= (the propensity
        score, R glm), then makes the groups alike in those columns and compares the column:
        test_method="weighting" (the default) weights each row by 1 divided by its chance of being in its own
        group (R WeightIt::weightit() and
        lm_weightit(), whose standard errors allow for the estimated weights); test_method="matching" pairs each row
        of one group with the row of the other group with the nearest score (R MatchIt::matchit(), 1:1
        nearest neighbour), with match_within=0.2 leaving out pairs further apart than 0.2 standard deviations
        of the logit of the score (Austin 2011). effect_for="everyone" (the default for weighting): the effect
        if everyone were in one group rather than the other (ATE); effect_for="<a group>" (needed for
        matching): the effect among the rows of that group (ATT). against= is the group compared with (default:
        the first in sorted order; with effect_for= a group, the other group).
        Prints the overlap of the scores, the balance table (standardised differences of each column before
        and after, R cobalt::bal.tab(); the guide is 0.1), the effect with its interval and p-value, and the
        assumptions it rests on. Gives back the effect row; show="balance" gives the balance table and
        show="propensity scores" the table with a column "propensity score". A yes or no column gives the
        difference in the chance of yes (a risk difference).
        test_method="matching on same values" matches each row only with rows of the other group that have exactly the
        same values in every allowing_for= column (R MatchIt::matchit(method = "exact")), with no propensity score;
        rows with no such row are left out, and the printout counts them. The effect is from lm() on the matched rows
        with robust standard errors (HC3), as the MatchIt vignette advises; effect_for= takes "everyone" or a group.
        When rows of "everyone", or of the effect_for= group, find no match, the effect is for the rows that found a
        match: the "effect for" column says "rows that found a match (ATM)", and "rows that found a match" counts them
        ("rows" is the rows used, before matching).
        Number columns need few values (cut them into groups first with table.add_group_column(...)).
        match_exactly_on=["race", "married"] with test_method="matching" pairs rows on the score only among rows with
        the same values of those columns (MatchIt exact = ~ race + married); they must be columns of allowing_for=.
        Other names: exact matching, MatchIt exact.
        """
        step = "compare_balanced_groups_of"
        from .risk_words import _event_value, _level, _rows_table

        level = _level(step, interval, EXAMPLE)
        test_method = _read_choice(step, "test_method", test_method, METHODS, {"weights": "weighting", "ipw": "weighting",
                                                                 "iptw": "weighting", "match": "matching",
                                                                 "exact": EXACT, "exact matching": EXACT,
                                                                 "matchit exact": EXACT})
        shown = None if show is None else _read_choice(step, "show", show, SHOW, {"propensity score": "propensity scores",
                                                                                   "balance table": "balance"})
        if shown == "propensity scores" and test_method == EXACT:
            raise SimplydataError(f'test_method="{EXACT}" uses no propensity score; leave out show=, or use '
                                  'show="balance" for the balance table.')
        for option, value in (("the column", column), ("for_each_group_in=", for_each_group_in)):
            self._need_name(step, option, value, EXAMPLE)
        allowing = [allowing_for] if isinstance(allowing_for, str) else list(allowing_for or [])
        if not allowing or not all(isinstance(a, str) for a in allowing):
            raise SimplydataError(f"{step}() needs allowing_for= with the columns to make the groups alike in (those "
                                  f"that affect both the group and the outcome).\nFor example, {EXAMPLE}")
        names = [column, for_each_group_in] + allowing
        if len(set(names)) != len(names):
            raise SimplydataError(f"{step}() needs different columns for the outcome, for_each_group_in= and "
                                  f"allowing_for=.\nFor example, {EXAMPLE}")
        if match_within is not None:
            if test_method == EXACT:
                raise SimplydataError('match_within= is the caliper of matching on the propensity score; test_method='
                                      f'"{EXACT}" uses no score, so leave match_within= out (or use '
                                      'test_method="matching").')
            if test_method != "matching":
                raise SimplydataError('match_within= is the caliper of matching; add test_method="matching".')
            if isinstance(match_within, bool) or not isinstance(match_within, (int, float)) or match_within <= 0:
                raise SimplydataError("match_within= is a number of standard deviations of the logit of the "
                                      "propensity score, such as match_within=0.2 (Austin 2011).")
        exact_on = []
        if match_exactly_on is not None:
            exact_on = [match_exactly_on] if isinstance(match_exactly_on, str) else (
                list(match_exactly_on) if isinstance(match_exactly_on, (list, tuple)) else None)
            if not exact_on or not all(isinstance(c, str) for c in exact_on):
                raise SimplydataError("match_exactly_on= names columns of allowing_for= whose values must be the same "
                                      'within a pair, such as match_exactly_on=["race", "married"].')
            if test_method == EXACT:
                raise SimplydataError(f'test_method="{EXACT}" already matches every allowing_for= column exactly; leave '
                                      "out match_exactly_on=.")
            if test_method != "matching":
                raise SimplydataError("match_exactly_on= is for matching on the propensity score: add "
                                      'test_method="matching" (pairs on the score, only among rows with the same values '
                                      "of those columns).")
            outside = [c for c in exact_on if c not in allowing]
            if outside:
                raise SimplydataError(f"match_exactly_on= names columns of allowing_for=; {_list_words(outside)} "
                                      f"{'is' if len(outside) == 1 else 'are'} not in it. Add "
                                      f"{'it' if len(outside) == 1 else 'them'} to allowing_for= too.")
            if len(set(exact_on)) != len(exact_on):
                raise SimplydataError("match_exactly_on= names each column once.")
        self._need_columns(*names)
        kept = self._two_columns_frame(step, names, EXAMPLE)
        groups_raw = kept[for_each_group_in].to_list()
        groups = sorted(set(groups_raw), key=lambda v: (str(type(v)), v))
        if len(groups) != 2:
            raise SimplydataError(f'{step}() compares two groups at a time; "{for_each_group_in}" has {len(groups)}. '
                                  "Keep two groups first, for example with table.keep_rows_where(...).")
        labels = [_label(g) for g in groups]

        def find(value, option):
            for g, lab in zip(groups, labels):
                if value == g or str(value) == lab:
                    return g
            raise SimplydataError(f'{option}="{value}" is not one of the groups in "{for_each_group_in}" '
                                  f"({_list_words(chr(34) + lab + chr(34) for lab in labels)}).")

        if effect_for is None and test_method == EXACT:
            raise SimplydataError(
                f'Say whose effect you want with effect_for=: "everyone" (ATE), or a group, such as effect_for='
                f'"{labels[1]}" (the effect among its rows, ATT). Matching on same values gives either.\nFor example, '
                f'table.{step}("{column}", for_each_group_in="{for_each_group_in}", allowing_for={allowing!r}, '
                f'test_method="{EXACT}", effect_for="{labels[1]}")')
        if effect_for is None:
            if test_method == "matching":
                raise SimplydataError(
                    "Matching pairs each row of one group with a row of the other, so it gives the effect among the "
                    f"rows of that group: say which with effect_for=, such as effect_for=\"{labels[1]}\". For the "
                    'effect for everyone, use test_method="weighting".\nFor example, '
                    f'table.{step}("{column}", for_each_group_in="{for_each_group_in}", allowing_for={allowing!r}, '
                    f'test_method="matching", effect_for="{labels[1]}")')
            effect = "everyone"
        elif isinstance(effect_for, str) and effect_for.strip().lower() in ("everyone", "all", "ate"):
            if test_method == "matching":
                raise SimplydataError('Nearest-neighbour matching gives the effect among one group\'s rows, not for '
                                      f'everyone: use test_method="weighting", or effect_for="{labels[1]}".')
            effect = "everyone"
        else:
            effect = find(effect_for, "effect_for")
        if effect != "everyone":
            focal = effect
            ref = next(g for g in groups if g is not focal and str(g) != str(focal))
            if against is not None and find(against, "against") == focal:
                raise SimplydataError(f'against= is the group compared with, so it cannot be the effect_for= group '
                                      f'("{_label(focal)}").')
        else:
            ref = groups[0] if against is None else find(against, "against")
            focal = next(g for g in groups if g is not ref and str(g) != str(ref))
            if against is None:
                print(f'Note: "{_label(focal)}" compared against "{_label(ref)}" (the first in sorted order, as R); '
                      "choose another with against=.")
        t = np.array([1.0 if (g == focal or str(g) == str(focal)) else 0.0 for g in groups_raw])
        values = kept[column].to_list()
        yes_words = None
        if self._frame.schema[column].is_numeric() and not set(values) <= {0, 1}:
            y = np.asarray(values, dtype=float)
        else:
            if len(set(values)) != 2:
                raise SimplydataError(f'{step}() needs numbers in "{column}", or two values (yes or no).')
            event, yes_words = _event_value(step, column, values, None, what="yes")
            yes_words = yes_words.replace("; choose with positive=", "")
            y = np.array([1.0 if v == event else 0.0 for v in values])
        same = [name for name in allowing if len(set(kept[name].to_list())) < 2]
        if same:  # R stops with "contrasts can be applied only to factors with 2 or more levels"
            raise SimplydataError(f"{_list_words(chr(34) + n + chr(34) for n in same)} {'has' if len(same) == 1 else 'have'} one value in every row "
                                  f"used, so {'it' if len(same) == 1 else 'they'} cannot make the groups more alike; "
                                  f"leave {'it' if len(same) == 1 else 'them'} out of allowing_for=.")
        columns, shown_names = {}, {}
        for i, name in enumerate(allowing):
            key = f"x{i + 1}"
            shown_names[key] = name
            if self._frame.schema[name].is_numeric():
                columns[key] = np.asarray(kept[name].to_list(), dtype=float)
            else:
                columns[key] = np.array(_labels_apart(name, kept[name].to_list()), dtype=object)
        exact_columns = allowing if test_method == EXACT else exact_on
        for name in exact_columns:  # same values must mean the same values: few numbers, labels that stay apart
            raw = kept[name].to_list()
            if self._frame.schema[name].is_numeric() and len(set(raw)) > EXACT_MOST_VALUES:
                raise SimplydataError(
                    f'"{name}" has {len(set(raw))} different values, so rows with the very same value are rare and most '
                    f"rows would find no match. Cut it into a few groups first, then match on those: "
                    f'table.add_group_column("{name} group", from_column="{name}", cut_at=[...]).')
            if len({_label(v) for v in raw}) != len(set(raw)):
                raise SimplydataError(f'"{name}" has different values that are written the same way (such as 1 and '
                                      '"1"); exact matching would treat them as one. Make them one kind first.')
        if test_method == EXACT:  # a guard: some combination of values must turn up in both groups
            cells = [tuple(_label(v) for v in row) for row in zip(*(kept[a].to_list() for a in allowing))]
            if not {c for c, k in zip(cells, t) if k == 1} & {c for c, k in zip(cells, t) if k == 0}:
                raise SimplydataError(f"No row found a row of the other group with the same values in "
                                      f"{_list_words(allowing)}, so nothing can be compared. Use fewer columns, or cut "
                                      "number columns into a few groups first (table.add_group_column(...)); or use "
                                      'test_method="matching".')
        n_focal, n_ref = int(t.sum()), int(len(t) - t.sum())
        if min(n_focal, n_ref) < 5 or len(t) < len(allowing) + 10:
            raise SimplydataError(f"{step}() needs more rows: {n_focal} in {_label(focal)} and {n_ref} in "
                                  f"{_label(ref)}, for {len(allowing)} columns to make alike.")
        from .causal_r import balance

        found = balance(test_method, effect, y, t, columns, level, match_within,
                        exact=[k for k, v in shown_names.items() if v in exact_on])
        if shown == "propensity scores":
            return self._with_scores(kept, names, found["ps"])
        # ---- 1. the propensity model, 2. overlap
        print(f'Groups made alike in {_list_words(allowing)} ({test_method}), then compared: "{column}" in '
              f'"{_label(focal)}" against "{_label(ref)}" ({len(t)} rows: {n_focal} and {n_ref}).')
        if test_method == EXACT:
            self._exact_overlap(found, allowing, for_each_group_in, focal, ref, effect)
        else:
            self._score_overlap(found["ps"], t, allowing, focal, ref, test_method, match_within)
        # ---- 3. the balance table
        rows_b = [self._balance_name(r, shown_names) for r in found["rows"]]
        width = max(len(r) for r in rows_b)
        print(f'Balance (standardised differences, positive: higher in "{_label(focal)}"; within 0.1 is the usual '
              "guide, Austin 2009):")
        print(f"  {'column':<{width}}  before  after")
        for name, before, after in zip(rows_b, found["before"], found["after"]):
            print(f"  {name:<{width}}  {_difference(before)}  {_difference(after)}")
        left = [n for n, a in zip(rows_b, found["after"]) if abs(a) > GUIDE]
        if shown == "balance":
            return _rows_table(lambda d: self._new_table(nw.from_dict(d, backend=self._frame.implementation)),
                               [{"column": n, "difference before": float(b), "difference after": float(a)}
                                for n, b, a in zip(rows_b, found["before"], found["after"])])
        if left:
            hint = (" cut those columns into fewer groups" if test_method == EXACT
                    else " try match_within=0.2, or add those columns' squares or groups"
                    if test_method == "matching" and match_within is None
                    else " try a smaller match_within=, or add those columns' squares or groups" if test_method == "matching"
                    else " add those columns' squares or groups to allowing_for=, or check the overlap")
            print(f"Note: {_list_words(left)} {'is' if len(left) == 1 else 'are'} still more than 0.1 apart after "
                  f"{test_method}: the groups are not fully alike, so the effect below may still mix in that difference;"
                  f"{hint}.")
        if test_method == "weighting":
            big = int((found["weights"] > BIG_WEIGHT).sum())
            if big:
                print(f"Note: {big} row{'' if big == 1 else 's'} {'has' if big == 1 else 'have'} a weight above "
                      f"{BIG_WEIGHT} (largest {_num(found['weights'].max())}): a few rows count for many, so the "
                      "answer rests on them. Check the overlap.")
        elif test_method == "matching":
            unmatched = found.get("unmatched")
            if unmatched is not None and unmatched.size == 2 and unmatched[1] > 0:
                n_left = int(unmatched[1])
                same = f" with the same {_list_words(exact_on)}" if exact_on else ""
                why = (f"no match{same} within {_num(match_within)} standard deviations" if match_within is not None
                       else f"no partner left{same}" if exact_on
                       else f'no partner left (\"{_label(ref)}\" has fewer rows)')
                print(f"Note: {n_left} row{'' if n_left == 1 else 's'} of \"{_label(focal)}\" had {why} and "
                      f"{'was' if n_left == 1 else 'were'} left out, so the effect is for the matched rows of that group "
                      "only.")
        # ---- 4. the effect
        # whom the effect is about: everyone (ATE) or the effect_for= group (ATT), unless rows of that population were
        # left out; then it is the effect in the rows that found a match (MatchIt's ATM: the vignette, "neither the
        # population ATT nor the population ATE"). Rows of the other group left out of an ATT change nothing.
        if test_method == EXACT:
            lost_focal = found["kept"][1] < found["all"][1]
            lost = lost_focal or found["kept"][0] < found["all"][0]
        else:
            unmatched = found.get("unmatched") if test_method == "matching" else None
            lost_focal = lost = bool(unmatched is not None and unmatched.size == 2 and unmatched[1] > 0)
        narrowed = lost if effect == "everyone" else lost_focal
        who = ("everyone (the average effect, ATE)" if effect == "everyone"
               else f'those in "{_label(focal)}" (the effect among them, ATT)')
        if narrowed:
            who = ("the rows that found a match (rows with no match are left out, so not everyone)"
                   if effect == "everyone" else
                   f'the rows of "{_label(focal)}" that found a match (rows with no match are left out)')
        thing = ("the chance of yes (a risk difference)" if yes_words else f'the average of "{column}"')
        est, low, high, p = (float(found[k][0]) for k in ("estimate", "low", "high", "p"))
        ci = f"{level:g} % CI"
        print(f"Effect for {who}: {thing} is {_num(est)} higher in \"{_label(focal)}\" than in \"{_label(ref)}\" "
              f"({ci} {_num(low)} to {_num(high)}), once the groups are made alike." if est >= 0 else
              f"Effect for {who}: {thing} is {_num(-est)} lower in \"{_label(focal)}\" than in \"{_label(ref)}\" "
              f"({ci} of how much lower: {_num(-high)} to {_num(-low)}), once the groups are made alike.")
        if yes_words:
            print(f'"{column}" is yes or no: {yes_words} counts as yes.')
        print(_p_sentence(p, if_none="the groups, once made alike, truly did not differ",
                          this="a difference this big or bigger"))
        # ---- 5. the assumptions and the method
        print((EXACT_ASSUMPTIONS if test_method == EXACT else ASSUMPTIONS).format(g=f'"{for_each_group_in}"',
                                                                                 y=f'"{column}"'))
        if test_method == "weighting":
            print(f"Method: inverse probability weighting (R WeightIt::weightit(method = \"glm\", estimand = "
                  f"\"{'ATE' if effect == 'everyone' else 'ATT'}\")), the effect from WeightIt::glm_weightit(family = gaussian), as lm_weightit(), with "
                  f"standard errors that allow for the estimated weights (M-estimation, z test); {BALANCE_FROM}.")
        elif test_method == EXACT:
            print(f"Method: exact matching on the values of {_list_words(allowing)} (R MatchIt::matchit(method = "
                  f"\"exact\", estimand = \"{'ATE' if effect == 'everyone' else 'ATT'}\")): each row is matched only "
                  "with rows of the other group that have the same values in all of them, with no propensity score; the "
                  "effect from lm(y ~ t, weights = weights) on MatchIt::match.data() with robust standard errors "
                  "(sandwich::vcovHC(type = \"HC3\"), lmtest::coeftest, t test); the MatchIt vignette \"Estimating "
                  "Effects After Matching\" advises HC3 errors for exact matching, which makes no pairs (its "
                  "marginaleffects::avg_comparisons() gives the same estimate and standard error, with a z test in place "
                  f"of the t test); {BALANCE_FROM}.")
        else:
            caliper = ("" if match_within is None else f", caliper {_num(match_within)} standard deviations of the "
                       "logit of the score (link = \"linear.logit\")")
            from .models import _r_name

            exactly = ("" if not exact_on else ", exact = ~ " + " + ".join(_r_name(c) for c in exact_on))
            within = ("" if not exact_on else f", only among rows with the same {_list_words(exact_on)}")
            print(f"Method: 1:1 nearest-neighbour matching on the propensity score without replacement{within} (R "
                  f"MatchIt::matchit(method = \"nearest\", distance = \"glm\"{caliper}{exactly})), the effect from lm() on the "
                  "matched rows with standard errors clustered on the pairs (sandwich::vcovCL, t test), as the "
                  "MatchIt vignette recommends; the vignette also adjusts for the matched columns in that model, "
                  f"which simplydata does not; {BALANCE_FROM}.")
            if match_within is not None:  # fix batch "silent wrong answers 2": MatchIt's caliper= is on the score
                print(f"Note: match_within= (caliper= in MatchIt) is on the logit of the score. MatchIt's own caliper = "
                      f"{_num(match_within)} without link = \"linear.logit\" is in standard deviations of the score "
                      "itself, so it matches other rows and gives another effect.")
        row = {"term": f"{_label(focal)} against {_label(ref)}", "estimate": est,
               "standard error": float(found["se"][0]), f"estimate {ci} low": low, f"estimate {ci} high": high,
               "p-value": p, "effect for": ("rows that found a match (ATM)" if narrowed else
                                            "everyone (ATE)" if effect == "everyone" else f"{_label(focal)} (ATT)"),
               "rows": len(t), **({"rows that found a match": int(round(found["kept"][0] + found["kept"][1]))}
                                  if test_method == EXACT else {}),
               "method": (f"{EXACT} (R MatchIt method = \"exact\")" if test_method == EXACT else
                                          f"{test_method} on the propensity score (R "
                                          f"{'WeightIt' if test_method == 'weighting' else 'MatchIt'})"
                                          + (f", exactly on {_list_words(exact_on)}" if exact_on else ""))}
        return _rows_table(lambda d: self._new_table(nw.from_dict(d, backend=self._frame.implementation)), [row])

    @staticmethod
    def _score_overlap(ps, t, allowing, focal, ref, test_method, match_within):
        print(f"Propensity score: each row's chance of being in \"{_label(focal)}\" given {_list_words(allowing)}, "
              f"from logistic regression (R glm(family = binomial)).")
        in_f, in_r = ps[t == 1], ps[t == 0]
        outside_f = int(((in_f < in_r.min()) | (in_f > in_r.max())).sum())
        outside_r = int(((in_r < in_f.min()) | (in_r > in_f.max())).sum())
        # what the rows outside the overlap do to the answer depends on the method (the statistics book, chapter 20:
        # "their effect is guessed from the model" was wrong for both, as neither fits a model of the outcome; "no row
        # like them" overstated it, as a row just past the edge can have a close neighbour; and with match_within=,
        # MatchIt's caliper=, a row there is left out unless a partner still free lies within the caliper)
        edge = " (the other group has no score that high or that low"
        if test_method == "weighting":
            outside_why = (edge + ", so for those rows the answer leans on the propensity model and on the other "
                           "group's nearest rows, which can get large weights).")
        elif match_within is None:
            outside_why = (edge + f': a row of "{_label(focal)}" above that range is paired with a partner of lower '
                           "score, and one below it with a partner of higher score).")
        else:
            outside_why = (edge + f': a row of "{_label(focal)}" there is paired only if a partner still free lies '
                           "within the caliper of match_within=, and is left out otherwise).")
        print(f"Overlap: the scores run from {_score(in_f.min())} to {_score(in_f.max())} in \"{_label(focal)}\" and "
              f"from {_score(in_r.min())} to {_score(in_r.max())} in \"{_label(ref)}\"; {outside_f} row"
              f"{'' if outside_f == 1 else 's'} of \"{_label(focal)}\" and {outside_r} of \"{_label(ref)}\" lie "
              "outside the other group's range" + (outside_why if outside_f + outside_r else "."))

    @staticmethod
    def _exact_overlap(found, allowing, for_each, focal, ref, effect):
        """test_method="matching on same values": how many rows of each group found a match (MatchIt's summary nn:
        the columns are the other group (t = 0) and the compared group (t = 1))."""
        every, kept = found["all"], found["kept"]
        counts = [(focal, int(round(kept[1])), int(round(every[1]))), (ref, int(round(kept[0])), int(round(every[0])))]
        print(" and ".join(f'{k} of {n} rows of "{for_each}" = {_label(g)}' for g, k, n in counts)
              + f" found a match with the same {_list_words(allowing)}.")
        if effect == "everyone" and any(k < n for _, k, n in counts):
            print("Rows with no match are left out, so the effect is for the rows that found a match only, not for "
                  "everyone.")
        elif effect != "everyone" and counts[0][1] < counts[0][2]:
            print(f'Rows with no match are left out, so the effect is for the rows of "{_label(focal)}" that found a '
                  f'match only, not for the whole "{_label(focal)}" group.')
        elif effect != "everyone" and counts[1][1] < counts[1][2]:
            print(f'Every row of "{_label(focal)}" found a match; the rows of "{_label(ref)}" with no match are left '
                  f'out, which does not change whom the effect is about (all of "{_label(focal)}").')

    @staticmethod
    def _balance_name(row, shown_names):
        """cobalt's row name ("x3_black") in the table's own names ("race: black")."""
        found = re.match(r"^(x\d+)(?:_(.*))?$", row)
        if not found or found.group(1) not in shown_names:
            return row
        name = shown_names[found.group(1)]
        return f"{name}: {found.group(2)}" if found.group(2) else name

    def _with_scores(self, kept, names, ps):
        """show="propensity scores": the table's rows used, with a column "propensity score"."""
        frame = kept.with_columns(nw.new_series("propensity score", ps.tolist(), nw.Float64,
                                                backend=self._frame.implementation))
        print(f"The propensity score of each of the {len(ps)} rows used (rows with an empty cell in "
              f"{_list_words(names)} left out): the chance of being in the compared group given the columns of "
              "allowing_for=, from logistic regression (R glm(family = binomial)).")
        return self._new_table(frame)
