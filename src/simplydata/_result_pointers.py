"""Result habits from statsmodels, SciPy and R on the table a word gives back: res.pvalue, res.params, fixef(m) ...

The habits batch (2026-11-30): a statsmodels, SciPy or R user reads a result through its attributes (res.params,
res.pvalues, res.conf_int(), res.bse, res.statistic, res.x, sol.t) or extractors (fixef, confint, summary). In
simplydata the result is a table, and those values are its columns. The pointer names the column of the table that
came back, so it can be copied and run: result.get_column("p-value"). Messages only: no new name.
"""

from __future__ import annotations

from ._errors import MissingWordError, SimplydataError

# the attribute names, and what they are called in the message
_EFFECT = ("effect", "odds ratio", "rate ratio", "hazard ratio", "risk ratio", "ratio of averages", "estimate",
           "difference", "slope")
_KINDS = {
    "effect": ("params coef coefficients coef_ fixef fixed_effects estimates", "the effects (statsmodels params, "
                                                                               "R coef() and fixef())"),
    "p": ("pvalue pvalues p_value p_values pval", "the p-values"),
    "se": ("bse standard_errors std_err stderr", "the standard errors"),
    "statistic": ("statistic tvalues zvalues tvalue zvalue fvalue", "the test statistic"),
    "ci": ("conf_int confint confidence_interval", "the 95 % confidence interval"),
    "df": ("df_resid df_model dof", "the degrees of freedom"),
    "fun": ("fun", "the smallest (or biggest) value found (SciPy res.fun)"),
    "x": ("x", "the place found (SciPy res.x)"),
    "t": ("t", "the times (SciPy sol.t)"),
    "y": ("y", "the values over time (SciPy sol.y)"),
    "summary": ("summary summary_frame summary2", "the summary"),
    "fit": ("rsquared rsquared_adj aic bic llf fitMeasures", "how well the model fits"),
    "variances": ("VarCorr cov_re", "the variances of the groups"),
    "tests": ("f_test wald_test compare_f_test compare_lr_test", "a test of several terms together"),
}
_NAMES = {name: kind for kind, (names, _) in _KINDS.items() for name in names.split()}
_RESULT_COLUMNS = ("p-value", "statistic", "term", "effect size")


def _columns_for(kind: str, columns: list[str]) -> list[str]:
    if kind == "effect":
        return [next(c for c in _EFFECT if c in columns)] if any(c in columns for c in _EFFECT) else []
    if kind == "p":
        return ["p-value"] if "p-value" in columns else []
    if kind == "se":
        return ["standard error"] if "standard error" in columns else []
    if kind == "statistic":
        return ["statistic"] if "statistic" in columns else []
    if kind == "df":
        return ["degrees of freedom"] if "degrees of freedom" in columns else []
    if kind == "ci":
        low = next((c for c in columns if c.endswith("CI low") and not c.startswith("effect size")), None)
        low = low or next((c for c in columns if c.endswith("CI low")), None)
        high = low[: -len("low")] + "high" if low else None
        return [low, high] if low and high in columns else []
    if kind == "fun":
        return [c for c in ("smallest value", "biggest value") if c in columns][:1]
    if kind == "x":
        if "smallest value" in columns or "biggest value" in columns:
            end = columns.index("smallest value" if "smallest value" in columns else "biggest value")
            return columns[:end]
        return []
    if kind == "t":  # a path over time (find_path_over_time) starts with its time column
        return ["time"] if columns[:1] == ["time"] else []
    if kind == "y":
        return columns[1:] if columns[:1] == ["time"] else []
    return []


class ResultNumber(float):
    """D7 (approved by Manish 2026-11-30): a word that gives back a plain number where SciPy gives a result object
    (r = table.find_correlation_between("hours", "marks"), as SciPy pearsonr) still gives a plain number: it adds,
    rounds and prints as one. The SciPy habits stop kindly: unpacking it (r, p = ...) and reading .statistic
    or .pvalue point to show="result table", which gives every number of the result as one row. So does a next
    word (....sort_by("hours")): the chain ends at a number, and the stop shows the order that works (chain sweep
    2026-12-22). It pickles and copies as a plain float."""

    def __new__(cls, value, call: str):
        number = super().__new__(cls, value)
        number._call = call
        return number

    def __reduce__(self):
        return (float, (float(self),))

    def __iter__(self):
        raise SimplydataError(f"The word gave back one number, r = {float(self):.4g}, so it cannot be unpacked into "
                              f"two (as SciPy's r, p = pearsonr(x, y)).\nThe sentence printed with it gives the p-value; "
                              f"show=\"result table\" gives r, its interval and the p-value as one row:\n"
                              f"  result = {self._call[:-1]}, show=\"result table\")\n"
                              '  result.get_column("p-value")')

    def __getattr__(self, name):
        kind = _NAMES.get(name)
        if name.startswith("_"):
            raise AttributeError(name)
        if kind not in ("effect", "p", "statistic", "ci", "df", "se"):
            raise self._chain_ends_here(name)
        column = "r" if kind in ("effect", "statistic") else "p-value"
        raise MissingWordError(f"simplydata has no step called .{name}(): the word gave back one number (r = "
                               f"{float(self):.4g}), not a SciPy result.\nshow=\"result table\" gives r, its interval "
                               f"and the p-value as one row:\n  result = {self._call[:-1]}, show=\"result table\")\n"
                               f"  result.get_column(\"{column}\")")

    def _chain_ends_here(self, name: str) -> MissingWordError:
        """The stop for a word written after this number, with the order of the words that works."""
        import inspect

        from .numbers.numbers import Numbers
        from .table import Table

        start, rest = self._call.split(".", 1)  # table.find_correlation_between(...) or numbers.find_correlation_with(...)
        said = (f"simplydata has no step called .{name}() here: the word before it gave back one number (r = "
                f"{float(self):.4g}), and the chain ends at a number.")
        word = getattr(Numbers if start == "numbers" else Table, name, None)
        if callable(word):
            if "_Same" in str(inspect.signature(word).return_annotation):  # a word that changes the table, then goes on
                said += f"\nWrite .{name}() before it:\n  {start}.{name}(...).{rest}"
            else:
                said += f"\nStart that step from the {start} again:\n  {start}.{name}(...)"
        return MissingWordError(f'{said}\nshow="result table" gives r, its interval and the p-value as a table, and a '
                                f'chain can go on from a table:\n  {self._call[:-1]}, show="result table")')


def result_attribute_error(columns, name: str) -> MissingWordError | None:
    """The pointer for result.<name> on a table that a word gave back, or None (not a result habit here)."""
    kind = _NAMES.get(name)
    if kind is None:
        return None
    columns = [str(c) for c in columns]
    what = _KINDS[kind][1]
    head = f"simplydata has no step called .{name}(): the word gave back a table (here called result)"
    if kind in ("summary", "fit", "variances", "tests"):
        if not any(c in columns for c in _RESULT_COLUMNS):
            return None
        if kind == "summary":
            one = ('; one row of it: result.keep_rows_where("term", is_equal_to="...")' if "term" in columns else "")
            return MissingWordError(f"{head}, and that table is the summary.\nWrite result.show() to see all of it"
                                    f"{one}. The sentence printed with it says the rest in words.")
        if "term" not in columns:
            return None
        if kind == "tests":
            return MissingWordError(f"{head}, with one row for each term; {what} is an equation of the effects, "
                                    'tested by test_whether= on explain(): table.explain("marks", using=["hours", '
                                    '"sleep"], test_whether=["hours = 0", "sleep = 0"]) (or "hours = sleep"), or a '
                                    'comparison of two models: table.compare_models("marks", using=["hours"], '
                                    'against=["hours", "breakfast"]) (the table you fitted on, with the smaller and '
                                    "the bigger list of columns).")
        if kind == "fit":
            return MissingWordError(f"{head}, with one row for each term; {what} (R squared, AIC, BIC) is printed in "
                                    'the sentence above it, and show="how well it fits" gives it back as a table of '
                                    "its own, one row per measure:\n"
                                    '  table = sdata.get_example("school")\n'
                                    '  fit = table.explain("marks", using=["hours", "breakfast"], show="how well it '
                                    'fits")\n'
                                    '  fit.get_cell_at("R squared", "value")\n'
                                    "table.compare_models(...) compares two models.")
        return MissingWordError(f"{head}, with one row for each term; {what} are printed in the sentence above it "
                                "(the variance between groups and within them), not kept in the table.\n"
                                'table.find_group_levels_of(...) gives the level of each group.')
    found = _columns_for(kind, columns)
    if not found:
        return None
    named = " and ".join(f'"{c}"' for c in found)
    plural = "columns" if len(found) > 1 else "column"
    gets = " and ".join(f'result.get_column("{c}")' for c in found[:2])
    return MissingWordError(f"{head}; {what}: its {named} {plural}.\nWrite {gets}, or for one value "
                            f'result.get_cell_at(row=0, column="{found[0]}").')
