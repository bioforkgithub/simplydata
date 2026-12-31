"""Patterns across many columns: principal components, clusters, distances, NMDS and PERMANOVA.

These words look at many number columns at once (for example the counts of ten plant species
in each plot of sdata.get_example("meadow")). columns=None uses every number column; give a list
to choose. Rows with an empty cell in the columns used are left out with a printed note, and
an add_ word gives them empty cells. PCA, distances and hierarchical clusters come from
statsmodels and SciPy; k-means, NMDS and PERMANOVA from R itself (simplydata[r]).

* add_principal_components / find_principal_components_of: principal component analysis by
  singular value decomposition of the centred (and, with same_scale=True, scaled) columns,
  exactly as R prcomp(x, scale. = TRUE). The sign of a component is arbitrary (flipping it
  changes nothing) and differs between maths libraries, so each component is turned so that
  its biggest weight is positive: the same answer on every computer, equal to R up to sign.
* add_clusters, test_method="k-means": R stats::kmeans(x, k, nstart = 25) itself (Hartigan-Wong),
  run through rpy2 after set.seed(seed), so the clusters are R's. Needs simplydata[r] and R.
  test_method="hierarchical": SciPy's agglomerative clustering on Euclidean distances, cut into
  how_many clusters; linkage="ward" is R hclust(method = "ward.D2"), and "average",
  "complete" and "single" are the R methods of the same name. Clusters are numbered 1, 2, 3
  in the order they first appear in the table, so the numbers do not jump between runs.
* find_distances_between_rows: "bray-curtis" (the R vegan::vegdist default), "euclidean",
  "manhattan", and "jaccard", which is vegan::vegdist(binary = TRUE): the share of the
  species present in either row that are present in only one of them (counts above 0 are
  "present").
* add_nmds: non-metric multidimensional scaling, R vegan::metaMDS() itself on vegdist
  distances (autotransform = FALSE, try = tries=, trymax = 100: R stops as soon as its best
  map repeats), run through rpy2 after
  set.seed(seed). Kruskal stress-1 as metaMDS reports it; the map is centred and turned so
  that NMDS1 holds the most spread (metaMDS default); rotation and signs are arbitrary.
  Clarke's (1993) rule of thumb reads the stress. Needs simplydata[r], R and vegan.
* compare_profiles_of: PERMANOVA, R vegan::adonis2(distances ~ group) itself, then the spread
  check vegan::betadisper() with vegan::permutest(), run through rpy2 after set.seed(seed),
  so pseudo-F, R squared and both permutation p-values are R's for the same seed. A note is
  printed when the spreads differ. Needs simplydata[r], R and vegan. test_method="anosim" runs
  vegan::anosim() with the same spread check; show="contributions" runs vegan::simper()
  (permutations = 0: Warton et al. 2012 show its p-values mislead) and gives no test.

S3c-1 (communities and resistomes) adds measure="aitchison" (zeros replaced by estimated small values,
R zCompositions::cmultRepl(method = "GBM", z.delete = FALSE), then vegan::vegdist("aitchison"), the
straight-line distance between the clr columns), "robust aitchison" (vegdist("robust.aitchison"), on
the values above 0 only) and "hellinger" (vegdist("hellinger")) to every distance word; these three
need R. A note says when Bray-Curtis is used on raw counts whose row totals differ more than two-fold
(the distances then partly measure sequencing depth). add_clusters gains measure= (hierarchical only),
how_many="automatic" (the largest average silhouette width, R cluster::silhouette, from 2 to 10
clusters), show="silhouette", and a linkage chosen by the measure ("ward" for straight-line
measures, "average" for the others; Ward is refused with Bray-Curtis, as it assumes straight-line
distances). The average silhouette width is printed whenever R is there.
"""

from __future__ import annotations

from .._typing import _Same

import math
import re

import narwhals as nw
import numpy as np

from .._errors import SimplydataError, friendly
from . import _compositions as comp
from .._memory_guard import need_memory, pair_bytes
from .community_r import R_BYTES_PER_PAIR, R_ONLY_MEASURES, distance_code, keep_fewer, packages_for, pairs_words
from .stat_tests import _labels_apart, _list_words, _num, _p_sentence, _p_shown, _skipped_note

CLUSTER_METHODS = ("k-means", "hierarchical")
LINKAGES = {"ward": "ward.D2", "average": "average", "complete": "complete", "single": "single",
            # batch 32 (S3): SciPy centroid, median and weighted; R hclust calls weighted "mcquitty", and its centroid
            # and median take squared distances (the heights are their square roots)
            "centroid": "centroid", "median": "median", "weighted": "mcquitty"}
# "jaccard" is said as presence / absence in every sentence: vegan's vegdist(x, "jaccard") is the quantitative one
# (fix batch "silent wrong answers 2")
MEASURES = {"bray-curtis": "Bray-Curtis", "euclidean": "Euclidean", "jaccard": "presence/absence Jaccard",
            "manhattan": "Manhattan", "aitchison": "Aitchison", "robust aitchison": "robust Aitchison",
            "hellinger": "Hellinger"}
MEASURE_R = {"bray-curtis": 'vegdist(x, "bray")', "euclidean": 'vegdist(x, "euclidean")',
             "jaccard": 'vegdist(x, "jaccard", binary = TRUE)', "manhattan": 'vegdist(x, "manhattan")',
             "aitchison": 'vegdist(x, "aitchison")', "robust aitchison": 'vegdist(x, "robust.aitchison")',
             "hellinger": 'vegdist(x, "hellinger")'}
# batch 32 (S2, approved by Manish 2026-11-28): more measures of find_distances_between_rows, each SciPy
# spatial.distance.pdist itself: measure -> (SciPy metric, the words of the sentence, on present / absent?)
MORE_MEASURES = {
    "correlation": ("correlation", "Correlation (1 minus the Pearson correlation of the two rows)", False),
    "dice": ("dice", "Dice (Sorensen)", True),
    "jensen-shannon": ("jensenshannon", "Jensen-Shannon (each row as shares of its total; natural logarithm)",
                       False),
    "mahalanobis": ("mahalanobis", "Mahalanobis (straight-line, allowing for the covariance of the columns)", False),
    "rogers-tanimoto": ("rogerstanimoto", "Rogers-Tanimoto", True),
    "russell-rao": ("russellrao", "Russell-Rao", True),
    "standardized euclidean": ("seuclidean", "Standardized Euclidean (each column divided by its standard "
                                             "deviation)", False),
    "sokal-sneath": ("sokalsneath", "Sokal-Sneath", True),
    "squared euclidean": ("sqeuclidean", "Squared Euclidean", False),
    "yule": ("yule", "Yule", True),
}
MORE_SPELLINGS = {"jensenshannon": "jensen-shannon", "jensen shannon": "jensen-shannon",
                  "rogerstanimoto": "rogers-tanimoto", "rogers tanimoto": "rogers-tanimoto",
                  "russellrao": "russell-rao", "russell rao": "russell-rao", "seuclidean": "standardized euclidean",
                  "standardised euclidean": "standardized euclidean", "sokalsneath": "sokal-sneath",
                  "sokal sneath": "sokal-sneath", "sqeuclidean": "squared euclidean", "sorensen": "dice"}
# measures that are straight-line (Euclidean) distances of some transform of the columns: Ward's linkage
# assumes these
STRAIGHT = ("euclidean", "aitchison", "hellinger")
# batch 32 (S3): the linkages that are defined only for straight-line distances (SciPy cluster.hierarchy.linkage:
# "centroid", "median" and "ward" are correct only with Euclidean distances)
STRAIGHT_ONLY = ("ward", "centroid", "median")
CLUSTER_SHOW = ("silhouette", "tree fit")
SHOW_SPELLINGS = {"cophenetic correlation": "tree fit"}  # the field's name for the tree fit (approved other name)
AUTOMATIC = "automatic"
MOST_AUTOMATIC = 10  # how_many="automatic" tries 2 to 10 clusters
PROFILE_METHODS = ("permanova", "anosim")
# the plant columns of sdata.get_example("meadow"), for the examples of the words that need columns=
MEADOW_PLANTS = ('["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", '
                 '"yarrow"]')
PROFILE_SHOW = ("contributions",)
DEPTH_FOLD = 2  # row totals more than two-fold apart: the depth note
# Kaufman & Rousseeuw (1990) give the bands at two decimals (0.71-1.00, 0.51-0.70, 0.26-0.50, 0.25 or less); said
# with the cut-offs _silhouette_reading uses, so that every width falls in the band its label names (0.253 is weak)
SILHOUETTE_GUIDE = ("above 0.70 strong, above 0.50 to 0.70 reasonable, above 0.25 to 0.50 weak and could be made by "
                    "the method, 0.25 or less no real structure")
KMEANS_STARTS = 25
R_SEED_MAX = 2 ** 31 - 1  # the largest seed R set.seed() takes
NMDS_TRIES_UP_TO = 100  # metaMDS trymax: more starts, until the best map repeats
# memory batch 2: the working memory of the steps on all pairs of rows, checked before they start (need_memory).
# Measured as the growth of the process's peak memory for the whole word (pandas and Polars tables, 1,500 to 4,000
# rows; MAINTAINING.md, "The memory guard"); each number is above what was measured (in brackets)
PAIR_BYTES = {
    "distances": 8,  # SciPy pdist: one number per pair of rows (8.0)
    "tree": 24,  # add_clusters(test_method="hierarchical"): SciPy linkage, the distances and its copy (16.9)
    "tree fit": 96,  # show="tree fit": the tree, the distances, cophenet and the table of every pair (80.4)
}
SQUARE_BYTES_PER_CELL = 24  # find_distances_between_rows: the square table and the result (19.5; 62 before batch 2)
YULE_BYTES_PER_CELL = 80  # measure="yule" also counts the four kinds of pairs on rows x rows tables (68.8)
# columns these words add; columns=None leaves them out
MADE_HERE = re.compile(r"^((PC|NMDS|PCo|CA|LD|ilr)\d+|(clr|alr)_.+)$")


# ---------------------------------------------------------------------------- small helpers
def _pct(share: float) -> str:
    return f"{share * 100:.1f} %"


def _quoted_list(names) -> str:
    return _list_words(f'"{n}"' for n in names)


def _distances(x, measure, step="find_distances_between_rows"):
    """Condensed distances between the rows of x, as R vegan::vegdist() (the Aitchison, robust Aitchison and
    Hellinger distances come from vegdist itself, through R, which checks its own memory first)."""
    from scipy.spatial.distance import pdist

    if measure in R_ONLY_MEASURES:
        from .community_r import r_distances

        return r_distances(x, measure)
    need_memory(step, pair_bytes(len(x), bytes_per_pair=PAIR_BYTES["distances"]),
                pairs_words("the distances", len(x), "SciPy spatial.distance.pdist"),
                f"To go on, {keep_fewer(PAIR_BYTES['distances'])}.")
    if measure == "euclidean":
        return pdist(x, "euclidean")
    if measure == "manhattan":
        return pdist(x, "cityblock")
    if measure == "bray-curtis":
        return pdist(x, "braycurtis")
    return pdist(x > 0, "jaccard")  # vegan binary = TRUE: decostand(x, "pa")


def _square(condensed, step="find_distances_between_rows"):
    """The square table (rows x rows) of condensed distances (SciPy squareform)."""
    from scipy.spatial.distance import squareform

    rows = int(round((1 + math.sqrt(1 + 8 * len(condensed))) / 2))
    need_memory(step, 8 * rows * rows, _square_words(rows), _square_way_out(rows))
    return squareform(condensed, checks=False)


def _square_words(rows: int) -> str:
    """The what= of need_memory for a rows x rows table of distances."""
    return f"a table of the distances between every two of the {rows:,} rows ({rows * rows:,} cells)"


def _square_way_out(rows: int, per_cell: int = SQUARE_BYTES_PER_CELL) -> str:
    """The way out when a square table of distances does not fit."""
    per_cell += PAIR_BYTES["distances"] / 2  # the condensed distances too: half a pair for each cell
    return (f"To go on, {keep_fewer(per_cell, per='cell')}. For the rows nearest to one place, "
            "table.find_nearest_rows_to(...) needs no square table, nor does table.add_clusters(...) (k-means) for "
            "groups of similar rows.")


def _square_need(rows: int, per_cell: int = SQUARE_BYTES_PER_CELL) -> tuple:
    """(bytes, what, instead) for need_memory before a square table of distances between rows (the condensed
    distances, the square table and its copy in the result counted)."""
    return (per_cell * rows * rows + pair_bytes(rows, bytes_per_pair=PAIR_BYTES["distances"]), _square_words(rows),
            _square_way_out(rows, per_cell))


def _first_appearance(labels):
    """Number the groups 1, 2, 3 ... in the order they first appear."""
    values, first = np.unique(labels, return_index=True)
    renumber = {old: new for new, old in enumerate(values[np.argsort(first)], 1)}
    return np.array([renumber[v] for v in labels], dtype=int)


def _sum_squares(x, labels):
    """(within-cluster, total) sums of squares."""
    total = float(((x - x.mean(axis=0)) ** 2).sum())
    within = 0.0
    for g in np.unique(labels):
        part = x[labels == g]
        within += float(((part - part.mean(axis=0)) ** 2).sum())
    return within, total


def _depth_note(measure, x):
    """Bray-Curtis on raw counts whose row totals differ more than two-fold partly measures sequencing depth.
    Also the note of measure="jaccard": presence / absence, where vegan's own default is the quantitative Jaccard
    (fix batch "silent wrong answers 2"); every word that reports distances calls this."""
    if measure == "jaccard":
        print('Note: measure="jaccard" uses presence / absence (a count above 0 is present), as R '
              'vegan::vegdist(x, "jaccard", binary = TRUE). The default of vegan, vegdist(x, "jaccard") without '
              "binary = TRUE, is the quantitative Jaccard and gives other distances.")
    if measure != "bray-curtis" or not comp.whole_numbers(x):
        return
    totals = x.sum(axis=1)
    if totals.min() > 0 and totals.max() > DEPTH_FOLD * totals.min():
        print(f"Note: the rows have very different totals (from {totals.min():,.0f} to {totals.max():,.0f}). If the "
              "totals come from the effort of sampling (such as sequencing depth), Bray-Curtis on raw counts mixes "
              'them with the make-up: turn the counts into shares first, or use measure="aitchison". If they are real '
              "amounts (such as plants in a plot), raw counts are right.")


def _permutation_p_sentence(p, permutations, if_none, this, not_shown):
    """The W2 sentence for a permutation p-value; at the floor (no shuffle as extreme) it says "at most", so
    p = 0.001 from 999 shuffles is not read as an exact number (independent review 6.1)."""
    if p * (permutations + 1) <= 1 + 1e-9:
        return (f"If {if_none}, {this} would turn up in at most about 1 of {permutations + 1} studies like this "
                f"one ({_p_shown(p)}, the smallest p that {permutations:,} shuffles can give).")
    return _p_sentence(p, if_none, this, not_shown)


def _columns_used(columns) -> str:
    return f"{len(columns)} columns ({comp.short_list(columns)})"


# ---------------------------------------------------------------------------- R (simplydata[r])
R_DISTANCE = {"bray-curtis": 'method = "bray"', "euclidean": 'method = "euclidean"',
              "manhattan": 'method = "manhattan"', "jaccard": 'method = "jaccard", binary = TRUE',
              "aitchison": 'method = "aitchison"', "robust aitchison": 'method = "robust.aitchison"',
              "hellinger": 'method = "hellinger"'}


def _r_kmeans(z, k, seed):
    """R stats::kmeans(z, k, nstart = 25) after set.seed(seed): (labels 1..k, between_SS / total_SS)."""
    from .._r import r_call

    out = r_call(f"set.seed({int(seed)}); fit <- stats::kmeans(z, centers = {int(k)}, nstart = {KMEANS_STARTS}); "
                 "list(cluster = fit$cluster, between = fit$betweenss, total = fit$totss)",
                 what="k-means (R stats::kmeans())", source="stats::kmeans",
                 python_note="scikit-learn KMeans is similar but finds other clusters; or use "
                             'test_method="hierarchical", which needs no R', z=z)
    total = float(out["total"][0])
    return out["cluster"].astype(int), (float(out["between"][0]) / total if total > 0 else 0.0)


def _nmds_tries(tries):
    """(try, trymax) for metaMDS: at least tries= random starts, then more up to 100 until the best repeats."""
    first = max(int(tries), 1)
    return first, max(first, NMDS_TRIES_UP_TO)


def _nmds_need(rows: int) -> tuple:
    """(bytes, what, instead) for need_memory before NMDS: vegdist and metaMDS with its random starts in R."""
    return (pair_bytes(rows, bytes_per_pair=R_BYTES_PER_PAIR["nmds"]),
            pairs_words("the NMDS map", rows, "R vegan::metaMDS"), f"To go on, {keep_fewer(R_BYTES_PER_PAIR['nmds'])}.")


def _r_nmds(x, measure, dimensions, tries, seed):
    """R vegan::metaMDS on vegdist distances, set.seed(seed): (points, stress, best repeated?)."""
    from .._r import r_call

    from .._r import need_r

    need_memory("add_nmds", *_nmds_need(len(x)))  # before R is asked anything (review of memory batch 3)
    need_r(packages_for(measure), "NMDS (R vegan::metaMDS())")
    out = r_call(f"set.seed({int(seed)}); " + distance_code(measure, x, step="add_nmds") +
                 f"fit <- vegan::metaMDS(d, k = {int(dimensions)}, try = {_nmds_tries(tries)[0]}, "
                 f"trymax = {_nmds_tries(tries)[1]}, "
                 "autotransform = FALSE, trace = 0); "
                 "list(points = unclass(fit$points), stress = fit$stress, "
                 "converged = isTRUE(as.numeric(fit$converged) > 0))",
                 packages=("vegan",), what="NMDS (R vegan::metaMDS())", source="vegan::metaMDS",
                 python_note="scikit-learn MDS(metric=False) is similar but gives a different stress", x=x)
    points = np.asarray(out["points"], dtype=float)
    if points.ndim == 1:
        points = points.reshape(len(x), dimensions, order="F")
    return points, float(out["stress"][0]), bool(out["converged"][0])


def _r_permanova(x, measure, groups, permutations, seed):
    """R vegan::adonis2, then betadisper and permutest, after set.seed(seed), as an R user runs them."""
    from .._r import r_call

    from .._r import need_r

    rows = len(x)
    need_memory("compare_profiles_of", pair_bytes(rows, bytes_per_pair=R_BYTES_PER_PAIR["permanova"]),
                pairs_words("PERMANOVA and its spread check", rows, "R vegan::adonis2 and betadisper"),
                f"To go on, {keep_fewer(R_BYTES_PER_PAIR['permanova'])}.")  # before R is asked anything
    need_r(packages_for(measure), "PERMANOVA (R vegan::adonis2())")
    out = r_call(f"set.seed({int(seed)}); " + distance_code(measure, x, step="compare_profiles_of") + "g <- factor(g); "
                 f"a <- vegan::adonis2(d ~ g, permutations = {int(permutations)}); "
                 f"b <- vegan::betadisper(d, g); t <- vegan::permutest(b, permutations = {int(permutations)}); "
                 "list(f = a$F[1], r2 = a$R2[1], p = a[['Pr(>F)']][1], spread_f = t$tab$F[1], "
                 "spread_p = t$tab[['Pr(>F)']][1], distances = as.numeric(b$distances))",
                 packages=("vegan",), source="vegan",
                 what="PERMANOVA (R vegan::adonis2()) and its spread check (vegan::betadisper())",
                 python_note="scikit-bio permanova gives the same F with another random p-value, but its spread "
                             "check (permdisp) gives different numbers", x=x, g=groups)
    return {k: (float(v[0]) if k != "distances" else np.asarray(v, dtype=float)) for k, v in out.items()}


# ---------------------------------------------------------------------------- the words
class PatternWords:
    # ------------------------------------------------------------------ helpers
    def _pattern_columns(self, step, columns, example, at_least=1, leave_out=()):
        """The columns to use: a list, one name, or None for every number column."""
        if columns is None:
            numbers = [c for c, d in self._frame.schema.items() if d.is_numeric() and c not in leave_out]
            earlier = getattr(self, "_pattern_made", set())
            made = [c for c in numbers if MADE_HERE.match(str(c)) or c in earlier]
            columns = [c for c in numbers if c not in made]
            if made:
                print(f"Note: left out {_list_words(made)} (made by an earlier pattern word); "
                      "give columns= to use them.")
            if not columns:
                raise SimplydataError(f"{step}() needs columns of numbers, and this table has none.\n"
                                      f"For example, {example}")
        elif isinstance(columns, str):
            columns = [columns]
        elif not isinstance(columns, (list, tuple)) or not all(isinstance(c, str) for c in columns):
            raise SimplydataError(f"{step}() needs columns= as a list of column names in quotes, or nothing "
                                  f"to use every number column.\nFor example, {example}")
        columns = list(dict.fromkeys(columns))
        if len(columns) < at_least:
            raise SimplydataError(f"{step}() needs at least {at_least} columns of numbers; it got "
                                  f"{len(columns)}.\nFor example, {example}")
        self._number_frame(step, columns)
        return columns

    def _pattern_matrix(self, step, columns, extra=(), least_rows=3):
        """(numbers of the complete rows, which rows were kept); skipped rows get a note."""
        frame = self._number_frame(step, columns)
        for name in extra:
            if frame.schema[name].is_float():
                frame = frame.with_columns(nw.col(name).fill_nan(None))
        keep = np.ones(len(frame), dtype=bool)
        for name in [*columns, *extra]:
            keep &= ~np.asarray(frame[name].is_null().to_numpy(), dtype=bool)
        _skipped_note(int((~keep).sum()), [*columns, *extra])
        values = np.column_stack([frame[c].to_numpy().astype(float) for c in columns])[keep]
        if len(values) < least_rows:
            raise SimplydataError(f"{step}() needs at least {least_rows} rows without empty cells; "
                                  f"it found {len(values)}.")
        return values, keep

    @staticmethod
    def _scaled(x, columns, same_scale):
        centred = x - x.mean(axis=0)
        if not same_scale:
            return centred
        spread = x.std(axis=0, ddof=1)
        flat = [c for c, s in zip(columns, spread) if not s > 0]
        if flat:
            raise SimplydataError(
                f"{_quoted_list(flat)} has the same value in every row, so it cannot be put on the same scale "
                "as the others (its standard deviation is 0).\nLeave it out with columns=[...]."
            )
        return centred / spread

    def _numbers_table(self, named_values, keep, constants):
        """show="numbers" of the add_ words that draw rows on a map: one row per row used (its number in the whole
        table, counting from 0, as in Python), the coordinates, and each number that belongs to the whole map (stress, the share
        of each axis) repeated on every row. The table itself does not change."""
        rows = np.flatnonzero(keep)
        data = {"row": [int(i) for i in rows]}
        for name, values in named_values:
            data[name] = [float(v) for v in values]
        for name, value in constants:
            data[name] = [float(value)] * len(rows)
        print('Gives back the numbers as a table (show="numbers"); the table itself does not change. Leave out show= '
              "to add the columns.")
        schema = {k: (nw.Int64 if k == "row" else nw.Float64) for k in data}
        return self._new_table(nw.from_dict(data, schema=schema, backend=self._frame.implementation))

    def _with_new_columns(self, what, named_values, keep, dtype=nw.Float64):
        """Add columns (values for the kept rows, empty cells for the others) as one undoable step."""
        base = nw.maybe_reset_index(self._frame)
        rows = np.flatnonzero(keep)
        series = []
        for name, values in named_values:
            full = [None] * len(keep)
            for i, v in zip(rows, values):
                if v is None or (isinstance(v, float) and math.isnan(v)):
                    continue  # an empty cell (such as a row with nothing to count)
                full[i] = int(v) if dtype == nw.Int64 else float(v)
            if dtype == nw.Int64 and not keep.all() and base.implementation.is_pandas():
                import pandas as pd  # whole numbers with empty cells need pandas' own "Int64"

                series.append(nw.from_native(pd.Series(full, name=name, dtype="Int64"), series_only=True))
            else:
                series.append(nw.new_series(name, full, dtype, backend=base.implementation))
        made = getattr(self, "_pattern_made", set()) | {name for name, _ in named_values}
        object.__setattr__(self, "_pattern_made", made)
        return self._change(what, base.with_columns(*series))

    @staticmethod
    def _check_measure(measure, x, columns, step="this word"):
        if measure == "aitchison":
            comp.check_zeros(step, x, columns, comp.ESTIMATED, 'with measure="aitchison"')
            return
        if measure in ("robust aitchison", "hellinger"):
            comp.check_not_negative(step, x, columns, f'with measure="{measure}"')
            comp.check_no_empty_rows(step, x, f'with measure="{measure}"')
            return
        if measure not in ("bray-curtis", "jaccard"):
            return
        if (x < 0).any():
            bad = [c for c, has in zip(columns, (x < 0).any(axis=0)) if has]
            raise SimplydataError(
                f'measure="{measure}" is for counts or amounts, which cannot be below 0, but '
                f"{_quoted_list(bad)} has values below 0.\nUse measure=\"euclidean\" for values that can be negative."
            )
        empty = int(((x > 0).sum(axis=1) == 0).sum())
        if empty:
            raise SimplydataError(
                f'measure="{measure}" cannot compare a row with nothing in it (every value 0), and '
                f"{empty} row{'s are' if empty > 1 else ' is'} like that. "
                "Remove them first, for example with table.remove_rows_where(...)."
            )

    @staticmethod
    def _check_whole(step, option, value, low, high=None, example=""):
        if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < low or (
                high is not None and value > high):
            span = f"from {low} to {high}" if high is not None else f"{low} or more"
            raise SimplydataError(f"{step}() needs {option} as a whole number {span}, not {value!r}.\n"
                                  f"For example, {example}")

    def _pca(self, step, columns, same_scale, example):
        columns = self._pattern_columns(step, columns, example, at_least=2)
        x, keep = self._pattern_matrix(step, columns)
        z = self._scaled(x, columns, same_scale)
        from statsmodels.multivariate.pca import PCA

        found = PCA(z, ncomp=min(z.shape), standardize=False, demean=False, normalize=False, method="svd")
        sdev = np.sqrt(np.asarray(found.eigenvals, dtype=float) / (len(z) - 1))  # as R prcomp() sdev
        share = sdev ** 2 / (sdev ** 2).sum()
        rotation = np.asarray(found.loadings, dtype=float)
        # the sign of a component is arbitrary and differs between maths libraries (macOS, Linux,
        # Windows): turn each one so its biggest weight is positive, the same on every computer
        biggest = rotation[np.abs(rotation).argmax(axis=0), np.arange(rotation.shape[1])]
        rotation = rotation * np.where(biggest < 0, -1.0, 1.0)
        return columns, keep, sdev, share, rotation, z @ rotation

    # ------------------------------------------------------------------ principal components
    @friendly
    def add_principal_components(self: _Same, columns=None, how_many=2, same_scale=True) -> _Same:
        """Add principal components: a few new columns that hold most of the spread of many columns.

        table = sdata.get_example("meadow")
        table.add_principal_components(how_many=2)
        Principal component analysis turns many related columns into new columns PC1, PC2 ...
        that do not overlap: PC1 holds the most spread, PC2 the most of what is left, and so
        on. The new columns are the scores of each row. columns=None uses every number
        column; same_scale=True (the default, as R prcomp(scale. = TRUE)) first puts each
        column on the same scale (mean 0, standard deviation 1) so that big numbers do not
        dominate; same_scale=False keeps the columns as they are (use it when all columns are
        the same kind of measure on the same scale). Prints how much of the spread each
        component explains and the 3 columns with the largest weights in each. The sign of a
        component is arbitrary: flipping it changes nothing. Rows with an empty cell get
        empty PC cells. table.find_principal_components_of() gives all the weights as a table.
        Method: singular value decomposition (statsmodels PCA), as R prcomp().
        """
        step = "add_principal_components"
        example = 'with sdata.get_example("meadow"): table.add_principal_components(how_many=2)'
        columns, keep, sdev, share, rotation, scores = self._pca(step, columns, same_scale, example)
        most = len(sdev)
        self._check_whole(step, "how_many=", how_many, 1, most, example)
        cumulative = np.cumsum(share)
        names = [f"PC{i}" for i in range(1, how_many + 1)]
        scale_words = ("each put on the same scale first (mean 0, standard deviation 1)" if same_scale
                       else "as they are (not rescaled)")
        parts = [f"{n} {_pct(share[i])}" for i, n in enumerate(names)]
        together = f" ({_pct(cumulative[how_many - 1])} together)" if how_many > 1 else ""
        print(f"Principal components of {len(columns)} columns ({', '.join(map(str, columns))}), {scale_words}: "
              f"{_list_words(parts)} of the spread{together}.")
        for i, n in enumerate(names):
            top = np.argsort(-np.abs(rotation[:, i]), kind="stable")[:3]
            print(f"  {n} weighs most on " + _list_words(f'"{columns[j]}" ({rotation[j, i]:.2f})' for j in top) + ".")
        print(f"Method: principal component analysis by singular value decomposition, as R prcomp(scale. = "
              f"{'TRUE' if same_scale else 'FALSE'}). Added {_list_words(names)} (the scores of each row). "
              "The sign of each component is arbitrary: flipping it changes nothing.")
        if how_many < most:
            print(f"There are {most} components in all; table.find_principal_components_of() shows them all.")
        return self._with_new_columns(
            f"add principal components {', '.join(names)} of {', '.join(map(str, columns))}",
            [(n, scores[:, i]) for i, n in enumerate(names)], keep)

    @friendly
    def find_principal_components_of(self: _Same, columns=None, same_scale=True) -> _Same:
        """A table of the principal components: how much spread each explains and the weight of each column.

        table = sdata.get_example("meadow")
        table.find_principal_components_of()
        One row per component (PC1, PC2 ...) with its standard deviation, the share of the
        spread it explains, the cumulative share, and one column of weights per original
        column, "weight of hours" and so on (the loadings, R prcomp()$rotation). A large
        weight, plus or minus, means the column counts a lot in that component. The sign of a
        component is arbitrary. same_scale=True puts each column on the same scale first, as
        R prcomp(scale. = TRUE).
        """
        step = "find_principal_components_of"
        example = 'with sdata.get_example("meadow"): table.find_principal_components_of()'
        columns, _, sdev, share, rotation, _ = self._pca(step, columns, same_scale, example)
        cumulative = np.cumsum(share)
        data = {"component": [f"PC{i}" for i in range(1, len(sdev) + 1)],
                "standard deviation": [float(v) for v in sdev],
                "spread explained (%)": [float(v * 100) for v in share],
                "cumulative (%)": [float(v * 100) for v in cumulative]}
        for j, c in enumerate(columns):
            data[f"weight of {c}"] = [float(v) for v in rotation[j]]
        print(f"Principal components of {len(columns)} columns: PC1 explains {_pct(share[0])} of the spread, "
              f"PC2 {_pct(share[1])} ({_pct(cumulative[1])} together). Method: singular value decomposition, as "
              f"R prcomp(scale. = {'TRUE' if same_scale else 'FALSE'}). The sign of each component is arbitrary.")
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    # ------------------------------------------------------------------ clusters
    def _cluster_choices(self, step, method, measure, linkage, example):
        """The linkage: given, or chosen by the measure ("ward" for straight-line measures, else "average"), the
        same rule as chart.draw_cluster_tree. Ward with a measure that is not a straight-line distance is refused,
        and so is any measure= with k-means."""
        if measure is not None:
            self._check_choice(step, "measure", measure, list(MEASURES))
            if method == "k-means":
                raise SimplydataError(
                    f'{step}() with test_method="k-means" works with straight-line distances to each cluster\'s '
                    f'average, so it takes no measure=. For {MEASURES[measure]} distances use '
                    f'test_method="hierarchical":\n  table.add_clusters(how_many=3, test_method="hierarchical", '
                    f'measure="{measure}")')
        if method != "hierarchical":
            return None, False
        straight = (measure or "euclidean") in STRAIGHT
        chosen = linkage if linkage is not None else ("ward" if straight else "average")
        self._check_choice(step, "linkage", chosen, list(LINKAGES))
        if chosen in STRAIGHT_ONLY and not straight:
            raise SimplydataError(
                f'linkage="{chosen}" assumes straight-line (Euclidean) distances, and {MEASURES[measure]} distances '
                'are not. Use linkage="average" (simplydata\'s choice for them), "complete", "single" or "weighted":\n'
                f'  table.add_clusters(how_many=3, test_method="hierarchical", measure="{measure}", linkage="average")')
        return chosen, linkage is None

    @staticmethod
    def _silhouette_reading(width):
        if width > 0.70:
            return "strong structure"
        if width > 0.50:
            return "reasonable structure"
        if width > 0.25:
            return "weak structure that could be made by the method"
        return "no real structure"

    @classmethod
    def _silhouette_width_text(cls, width):
        """The width with 2 decimals, or more when 2 would put it in another band of the guide (0.253 shows as 0.253,
        not as 0.25, which the guide calls no real structure; 0.25001 shows as 0.25001, not as 0.2500)."""
        for digits in range(2, 16):
            text = f"{width:.{digits}f}"
            if cls._silhouette_reading(float(text)) == cls._silhouette_reading(width):
                return text
        return repr(float(width))

    @friendly(renamed={"method": "test_method", "seed": "with_seed"})
    def add_clusters(self: _Same, columns=None, how_many=3, test_method="k-means", same_scale=True, with_seed=1, name="cluster",
                     linkage=None, measure=None, show=None) -> _Same:
        """Sort the rows into groups of similar rows (clusters), in a new column.

        table = sdata.get_example("meadow")
        table.add_clusters(how_many=3)
        test_method="k-means" (the default) finds how_many clusters whose rows are as close as
        possible to their cluster's average, from 25 random starts (as R kmeans(nstart = 25));
        with_seed= makes the result the same every time. test_method="hierarchical" joins the closest
        rows step by step and cuts the tree into how_many clusters; linkage="ward" (R
        hclust(method = "ward.D2")), "average", "complete" or "single". measure= (hierarchical
        only) takes the measures of find_distances_between_rows, such as "bray-curtis" for counts;
        without it the distances are straight-line ones. simplydata chooses linkage="ward" for
        straight-line distances and "average" for the others (Ward assumes straight lines, so
        it is refused with Bray-Curtis); chart.draw_cluster_tree() makes the same choice.
        same_scale=True (the default) puts each column on the same scale first (R scale()) for
        straight-line distances. how_many="automatic" tries 2 to 10 clusters and keeps the number
        with the largest average silhouette width (needs R). The clusters are numbered 1, 2, 3
        in the order they first appear in the table. Prints the size of each cluster, the share
        of the spread that lies between clusters (straight-line distances), and the average
        silhouette width (R cluster::silhouette, when R is there) with Kaufman and Rousseeuw's
        guide. Clusters always appear, even in random data: the width says how clearly the clusters
        are apart, and it does not prove that they are real. how_many="automatic" starts at 2, so it can
        never say that there is only one group. show="silhouette" gives each row's width instead of the table. Rows
        with an empty
        cell get an empty cluster cell.
        More linkages (SciPy cluster.hierarchy): "centroid" (the distance between the clusters' centres) and
        "median" (the centre of a joined cluster halfway between its two parts), for straight-line distances only,
        as R hclust() on squared distances; "weighted" (the average of the two parts' distances, R
        hclust(method = "mcquitty")). show="tree fit" (hierarchical) gives each pair of rows with its distance and
        the height at which the tree joins them (SciPy cophenet), and prints the cophenetic correlation between the
        two: how well the tree keeps the distances (1 = exactly).
        """
        step = "add_clusters"
        example = 'with sdata.get_example("meadow"): table.add_clusters(how_many=3)'
        self._check_choice(step, "test_method", test_method, CLUSTER_METHODS)
        if show is not None:
            if isinstance(show, str) and show.strip().lower() in SHOW_SPELLINGS:  # an approved other name
                show = SHOW_SPELLINGS[show.strip().lower()]
            self._check_choice(step, "show", show, CLUSTER_SHOW)
            if show == "tree fit" and test_method != "hierarchical":
                raise SimplydataError('show="tree fit" says how well the tree of hierarchical clustering keeps the '
                                      'distances, so it goes with test_method="hierarchical":\n'
                                      '  table.add_clusters(how_many=3, test_method="hierarchical", show="tree fit")')
        linkage, chose_linkage = self._cluster_choices(step, test_method, measure, linkage, example)
        if not isinstance(name, str) or not name.strip():
            raise SimplydataError(f"{step}() needs name= as the new column's name in quotes.\nFor example, {example}")
        columns = self._pattern_columns(step, columns, example, leave_out=(name,))
        x, keep = self._pattern_matrix(step, columns)
        automatic = how_many == AUTOMATIC
        if automatic:
            if len(x) < 4:
                raise SimplydataError(f'how_many="automatic" needs at least 4 rows to compare numbers of clusters; '
                                      f"there are {len(x)}.")
        elif isinstance(how_many, str):
            raise SimplydataError(f'{step}() needs how_many= as a whole number, or how_many="automatic" (the number '
                                  f"with the largest average silhouette width).\nFor example, {example}")
        else:
            self._check_whole(step, "how_many=", how_many, 2, len(x) - 1, example)
        plain = measure in (None, "euclidean")
        if plain:
            z = self._scaled(x, columns, same_scale)
        else:
            self._check_measure(measure, x, columns, step)
            _depth_note(measure, x)
            z = x
        if test_method == "k-means":
            self._check_whole(step, "with_seed=", with_seed, 0, R_SEED_MAX, example)
        from .community_r import need_silhouette_room, silhouette_left_out, silhouettes

        if automatic:  # the silhouette widths choose the number: refuse before any R call when they do not fit
            need_silhouette_room(step, len(x), "Give how_many= a number: the clusters are then made, and the "
                                 "silhouette width is left out when it does not fit.")
        elif show == "silhouette":
            need_silhouette_room(step, len(x), 'Leave out show="silhouette": the clusters are then made, and the '
                                 "silhouette width is left out when it does not fit.")
        tree = None
        inverted = False
        if test_method == "hierarchical":
            from scipy.cluster.hierarchy import linkage as make_tree

            per_pair = PAIR_BYTES["tree fit" if show == "tree fit" else "tree"]
            need_memory(step, pair_bytes(len(x), bytes_per_pair=per_pair),
                        pairs_words("hierarchical clustering", len(x), "SciPy cluster.hierarchy.linkage"),
                        f'To go on, {keep_fewer(per_pair)}; or use test_method="k-means", which needs no distances '
                        "between pairs of rows.")
            tree = (make_tree(z, method=linkage, metric="euclidean") if plain
                    else make_tree(_distances(x, measure, step), method=linkage))
            if linkage in ("centroid", "median"):
                from scipy.cluster.hierarchy import is_monotonic

                inverted = not is_monotonic(tree)
                if inverted:
                    print(f"Note: with {linkage} linkage this tree has an inversion: a later join is lower than an "
                          "earlier one (SciPy is_monotonic). The clusters are cut by SciPy fcluster(criterion="
                          '"maxclust"); R cutree refuses a tree with inversions.')

        def cut(k):
            if test_method == "k-means":
                if len(np.unique(z, axis=0)) < k:
                    raise SimplydataError(f"There are only {len(np.unique(z, axis=0))} different rows, so they cannot "
                                          f"make {k} clusters.")
                return _r_kmeans(z, k, with_seed)
            from scipy.cluster.hierarchy import fcluster

            return fcluster(tree, k, criterion="maxclust"), None

        sil_measure = None if plain else measure
        if automatic:
            tried = []
            for k in range(2, min(MOST_AUTOMATIC, len(x) - 1) + 1):
                labels_k, between_k = cut(k)
                if len(np.unique(labels_k)) < 2:
                    continue
                tried.append((k, labels_k, between_k, silhouettes(_first_appearance(labels_k), z, sil_measure)))
            if not tried:
                raise SimplydataError("The rows could not be cut into 2 or more clusters.")
            best = max(tried, key=lambda t: (t[3]["average"], -t[0]))  # the largest width; on a tie, fewer clusters
            how_many, labels, between, sil = best[0], best[1], best[2], best[3]
            print("Average silhouette width for each number of clusters: "
                  + ", ".join(f"{t[0]}: {t[3]['average']:.2f}" for t in tried)
                  + f'. how_many="automatic": simplydata chooses the number with the largest, {how_many}.')
        else:
            labels, between = cut(how_many)
            sil = None
        if test_method == "k-means":
            how = (f"k-means (Hartigan-Wong) with {KMEANS_STARTS} random starts, run in R: set.seed({with_seed}); "
                   f"kmeans(x, {how_many}, nstart = {KMEANS_STARTS})")
        elif plain and linkage in ("centroid", "median"):
            how = (f"hierarchical clustering on Euclidean distances with {linkage} linkage (SciPy "
                   f'cluster.hierarchy.linkage), the tree of R hclust(dist(x)^2, method = "{LINKAGES[linkage]}") (R '
                   "takes squared distances, and its heights are the squares of SciPy's), "
                   + (f'cut by SciPy fcluster(t={how_many}, criterion="maxclust"), which gives at most '
                      f"{how_many} clusters" if inverted
                      else f"and cutree(k = {how_many})"))
        elif plain:
            how = (f"hierarchical clustering on Euclidean distances with {linkage} linkage, as R "
                   f'hclust(dist(x), method = "{LINKAGES[linkage]}") and cutree(k = {how_many})')
        elif linkage in ("centroid", "median"):
            how = (f"hierarchical clustering on {MEASURES[measure]} distances with {linkage} linkage (SciPy "
                   f"cluster.hierarchy.linkage), the tree of R hclust(vegan::{MEASURE_R[measure]}^2, method = "
                   f'"{LINKAGES[linkage]}"), '
                   + (f'cut by SciPy fcluster(t={how_many}, criterion="maxclust"), which gives at most '
                      f"{how_many} clusters" if inverted
                      else f"and cutree(k = {how_many})"))
        else:
            how = (f"hierarchical clustering on {MEASURES[measure]} distances with {linkage} linkage, as R "
                   f'hclust(vegan::{MEASURE_R[measure]}, method = "{LINKAGES[linkage]}") and cutree(k = {how_many})')
        labels = _first_appearance(labels)
        found = int(labels.max())
        sizes = np.bincount(labels)[1:]
        scale_words = " (each put on the same scale first)" if same_scale and plain else ""
        line = (f"Made {found} clusters of {len(x)} rows from {_columns_used(columns)}{scale_words}: sizes "
                f"{_list_words(str(s) for s in sizes)} (clusters {_list_words(str(i) for i in range(1, found + 1))}, "
                "numbered in the order they first appear).")
        if plain:
            if test_method != "k-means":
                within, total = _sum_squares(z, labels)
                between = 1 - within / total if total > 0 else 0.0
            line += (f" {_pct(between)} of the spread lies between the clusters (between-cluster / total sum of "
                     "squares); the rest is within them.")
        print(line)
        if found < how_many:
            why = "it has an inversion (see above)" if inverted else "of tied heights"
            print(f"Note: the tree could only be cut into {found} clusters, not {how_many}, because {why}.")
        left_out = None
        if sil is None:
            from .._r import r_ready

            ready = r_ready(("cluster",) + (packages_for(measure) if not plain else ()))
            left_out = silhouette_left_out(step, len(z)) if ready and found >= 2 and show is None else None
            if ready and found >= 2 and left_out is None:
                sil = silhouettes(labels, z, sil_measure)
            elif show == "silhouette":
                from .._r import need_r

                need_r(("cluster",), "The silhouette widths (R cluster::silhouette())")
        if left_out is not None:  # too big for the memory one word may use: an extra figure, so left out
            print(left_out)
        elif sil is not None:
            print(f"Average silhouette width {self._silhouette_width_text(sil['average'])}: "
                  f"{self._silhouette_reading(sil['average'])} "
                  f"(Kaufman & Rousseeuw's guide: {SILHOUETTE_GUIDE}; R cluster::silhouette). Clusters "
                  "always appear, even in random data.")
        else:
            print("Note: the silhouette width, which says how clearly the clusters are apart, needs R (cluster package).")
        if chose_linkage:
            print(f'simplydata chooses linkage="{linkage}" for {MEASURES[measure or "euclidean"]} distances (the same '
                  "as chart.draw_cluster_tree).")
        print(f"Method: {how}." + (f' Added the column "{name}".' if show is None else ""))
        if show == "silhouette":
            rows = np.flatnonzero(keep)
            data = {"row": [int(r) for r in rows], name: [int(v) for v in labels],
                    "next best cluster": [int(v) for v in sil["neighbour"]],
                    "silhouette width": [float(v) for v in sil["width"]]}
            print("Gave back each row's silhouette width (near 1: well inside its cluster; near 0: between two; below "
                  "0: probably in the wrong one) and the cluster it is next closest to.")
            return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
        if show == "tree fit":
            return self._tree_fit(tree, z if plain else x, plain, measure, keep, linkage)
        return self._with_new_columns(f'add clusters "{name}" ({test_method}, {found}) of {", ".join(map(str, columns))}',
                                      [(name, labels)], keep, dtype=nw.Int64)

    def _tree_fit(self, tree, values, plain, measure, keep, linkage):
        """show="tree fit" (batch 32, S3): each pair of rows, its distance and the height at which the tree joins the
        two (SciPy cophenet), and the cophenetic correlation between them (as R cor(cophenetic(h), d))."""
        from scipy.cluster.hierarchy import cophenet
        from scipy.spatial.distance import pdist

        need_memory("add_clusters", pair_bytes(len(values), bytes_per_pair=PAIR_BYTES["tree fit"]),
                    pairs_words('the tree fit (show="tree fit")', len(values), "SciPy cluster.hierarchy.cophenet"),
                    f"To go on, {keep_fewer(PAIR_BYTES['tree fit'])}.")
        d = pdist(values, "euclidean") if plain else _distances(values, measure, "add_clusters")
        r, heights = cophenet(tree, d)
        rows = np.flatnonzero(keep)
        first, second = np.triu_indices(len(rows), k=1)  # the order of SciPy's condensed distances
        name = MEASURES[measure or "euclidean"]
        print(f"Cophenetic correlation {r:.3f} between the {name} distances and the heights at which the tree "
              f"({linkage} linkage) joins each pair of rows: how well the tree keeps the distances (1 = exactly). "
              "SciPy cluster.hierarchy.cophenet, as R cor(cophenetic(hclust(d)), d).")
        print('Gave back each pair of rows with its distance and its height in the tree (show="tree fit"); the table '
              "itself does not change.")
        # straight from NumPy (memory batch 2): the same numbers as the Python ints and floats before, in less memory
        data = {"first row": rows[first].astype(np.int64), "second row": rows[second].astype(np.int64),
                "distance": np.asarray(d, dtype=np.float64),
                "height in the tree": np.asarray(heights, dtype=np.float64)}
        schema = {"first row": nw.Int64, "second row": nw.Int64, "distance": nw.Float64,
                  "height in the tree": nw.Float64}
        return self._new_table(nw.from_dict(data, schema=schema, backend=self._frame.implementation))

    # ------------------------------------------------------------------ distances
    def _labels(self, step, names, keep, example):
        if names is None:
            return "row", [str(i) for i in np.flatnonzero(keep)]
        if not isinstance(names, str):
            raise SimplydataError(f"{step}() needs names= as one column name in quotes.\nFor example, {example}")
        self._need_columns(names)
        values = self._frame[names].to_list()
        labels = ["" if values[i] is None else str(values[i]) for i in np.flatnonzero(keep)]
        if len(set(labels)) < len(labels):
            twice = sorted({lab for lab in labels if labels.count(lab) > 1})[:3]
            raise SimplydataError(f'names= needs a different name in each row, but "{names}" has '
                                  f"{_quoted_list(twice)} more than once.")
        if names in labels:
            raise SimplydataError(f'names= cannot use "{names}": one of its rows is also called "{names}".')
        return names, labels

    @friendly
    def find_distances_between_rows(self: _Same, columns=None, measure="bray-curtis", names=None,
                                    power=None) -> _Same:
        """How different each row is from every other row: a square table of distances.

        table = sdata.get_example("meadow")
        plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
        table.find_distances_between_rows(columns=plants, names="plot")
        columns= is required: the columns to compare the rows on, so that a row number, a temperature or a
        read total is never counted in the distances (it would change every distance without a word).
        measure="bray-curtis" (the default, as R vegan::vegdist()) is the usual measure for
        counts of species: 0 when two rows have the same counts, 1 when they share nothing.
        "jaccard" uses only present / absent (a count above 0 is present), as
        vegan::vegdist(binary = TRUE): the share of the species found in either row that are
        found in only one. "euclidean" is the straight-line distance and "manhattan" the sum
        of the differences.
        "aitchison" (needs R) is for counts that are parts of a whole, such as a resistome
        or microbiome table: the straight-line distance between the log ratios (clr) of the rows,
        after zeros are replaced by estimated small values (R zCompositions, then
        vegan::vegdist("aitchison")); "robust aitchison" uses the values above 0 only and needs no
        replacement; "hellinger" is the straight-line distance between the square roots of the
        rows' shares. "minkowski" with power= (such as power=3) is the p-th root of the total of the differences
        to the power p: power=1 is "manhattan", power=2 "euclidean" (SciPy spatial.distance.cdist, as R
        dist(method = "minkowski", p =)).
        More measures, each SciPy spatial.distance.pdist itself: "squared euclidean", "standardized euclidean" (each
        column divided by its standard deviation), "mahalanobis" (allowing for the covariance of the columns; it
        needs more rows than columns), "correlation" (1 minus the correlation of the two rows), "jensen-shannon"
        (each row as shares of its total, for counts or amounts), and, on present / absent (a value above 0 is
        present, as "jaccard"), "dice", "rogers-tanimoto", "russell-rao", "sokal-sneath" and "yule".
        names= is a column whose values label the rows and columns.
        """
        step = "find_distances_between_rows"
        example = (f'with sdata.get_example("meadow"): table.find_distances_between_rows(columns={MEADOW_PLANTS}, '
                   'names="plot")')
        leave = (names,) if isinstance(names, str) else ()
        columns = self._required_columns(step, columns, example, at_least=1, leave_out=leave, counts=False)
        if isinstance(measure, str):
            measure = MORE_SPELLINGS.get(measure.strip().lower(), measure)
        if (power is not None) != (measure == "minkowski"):
            raise SimplydataError('power= goes with measure="minkowski", which needs it: a number of 1 or more, such '
                                  'as find_distances_between_rows(measure="minkowski", power=3).')
        if measure in MORE_MEASURES:
            return self._more_distances(step, columns, measure, names, example)
        if measure != "minkowski":
            self._check_choice(step, "measure", measure, list(MEASURES) + ["minkowski"] + list(MORE_MEASURES))
        elif isinstance(power, bool) or not isinstance(power, (int, float, np.integer, np.floating)) \
                or not power >= 1 or not np.isfinite(power):
            raise SimplydataError("power= needs a number of 1 or more (below 1 it is not a distance), such as "
                                  "power=3.")
        x, keep = self._pattern_matrix(step, columns, least_rows=2)
        if measure != "minkowski":
            self._check_measure(measure, x, columns, step)
        first, labels = self._labels(step, names, keep, example)
        need_memory(step, *_square_need(len(x)))
        if measure == "minkowski":  # families for 100 %, batch 21 (plan section 2.9); spatial.minkowski_distance
            from scipy.spatial.distance import cdist  # is deprecated (SciPy 1.20 drops it): cdist does the same

            square = cdist(x, x, "minkowski", p=float(power))
        else:
            square = _square(_distances(x, measure, step), step)
        data = {first: labels}
        for j, lab in enumerate(labels):  # each column straight from NumPy (memory batch 2): the same numbers
            data[lab] = square[:, j]
        if measure == "minkowski":
            print(f"Minkowski distances (power {float(power):g}) between {len(x)} rows from {_columns_used(columns)} "
                  f"(SciPy spatial.distance.cdist, metric \"minkowski\", as R dist(x, \"minkowski\", p = "
                  f"{float(power):g})). 0 means the "
                  "same; the bigger, the more different.")
            return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
        print(f"{MEASURES[measure]} distances between {len(x)} rows from {_columns_used(columns)}, as R vegan::"
              f"{MEASURE_R[measure]}. 0 means the same; the bigger, the more different.")
        _depth_note(measure, x)
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    def _more_distances(self, step, columns, measure, names, example):
        """The measures of batch 32 (S2): SciPy spatial.distance.pdist with the metric of MORE_MEASURES; the present /
        absent ones on x > 0, as "jaccard" (vegan binary = TRUE)."""
        from scipy.spatial.distance import pdist

        metric, words, present = MORE_MEASURES[measure]
        x, keep = self._pattern_matrix(step, columns, least_rows=2)
        if present or measure == "jensen-shannon":
            if (x < 0).any():
                bad = [c for c, has in zip(columns, (x < 0).any(axis=0)) if has]
                raise SimplydataError(
                    f'measure="{measure}" is for counts or amounts (present above 0), which cannot be below 0, but '
                    f"{_quoted_list(bad)} has values below 0.\nUse measure=\"euclidean\" for values that can be "
                    "negative.")
        if present:  # review of batch 32: a row with nothing present has no Dice, Sokal-Sneath or Yule distance,
            # and SciPy gives some of them as 0; refused for all five, as measure="jaccard" refuses it
            empty = int((~(x > 0).any(axis=1)).sum())
            if empty:
                raise SimplydataError(
                    f'measure="{measure}" cannot compare a row with nothing present (every value 0), and '
                    f"{empty} row{'s are' if empty > 1 else ' is'} like that. "
                    "Remove them first, for example with table.remove_rows_where(...).")
        if measure == "standardized euclidean":
            flat = [c for c, s in zip(columns, x.std(axis=0, ddof=1)) if not s > 0]
            if flat:
                raise SimplydataError(f'measure="standardized euclidean" divides each column by its standard '
                                      f"deviation, and {_quoted_list(flat)} has the same value in every row (standard "
                                      "deviation 0).\nLeave it out with columns=[...].")
        if measure == "mahalanobis" and len(x) <= len(columns):
            raise SimplydataError(f'measure="mahalanobis" needs more rows than columns to work out the covariance of '
                                  f"the columns; there are {len(x)} rows and {len(columns)} columns.\nUse fewer "
                                  'columns, or measure="standardized euclidean".')
        first, labels = self._labels(step, names, keep, example)
        need_memory(step, *_square_need(len(x), YULE_BYTES_PER_CELL if measure == "yule" else SQUARE_BYTES_PER_CELL))
        try:
            with np.errstate(divide="ignore", invalid="ignore"):
                condensed = pdist(x > 0 if present else x, metric)
        except np.linalg.LinAlgError:
            raise SimplydataError('measure="mahalanobis" cannot be used here: the columns are tied to each other (one '
                                  "is made from the others), so their covariance has no inverse.\nLeave out a "
                                  'column, or use measure="standardized euclidean".') from None
        if not np.isfinite(condensed).all():
            why = {"correlation": "a row with the same value in every column has no correlation",
                   "jensen-shannon": "a row with nothing in it (every value 0) has no shares",
                   "mahalanobis": "the covariance of the columns cannot be inverted"}.get(
                measure, "a row with nothing present (every value 0) cannot be compared")
            raise SimplydataError(f'measure="{measure}" gives no distance for some pairs of rows: {why}. Remove those '
                                  "rows first, for example with table.remove_rows_where(...), or choose another "
                                  "measure.")
        square = _square(condensed, step)
        data = {first: labels}
        for j, lab in enumerate(labels):  # each column straight from NumPy (memory batch 2): the same numbers
            data[lab] = square[:, j]
        if measure == "yule":  # Yule's 2bc / (ad + bc) has no value when ad + bc = 0; SciPy then gives 0
            p = (x > 0).astype(float)
            a, b, c, d = p @ p.T, p @ (1 - p).T, (1 - p) @ p.T, (1 - p) @ (1 - p).T
            undefined = int(np.triu((a * d + b * c == 0) & (b + c > 0), k=1).sum())
            if undefined:
                print(f"Note: {undefined} pair{'s' if undefined != 1 else ''} of different rows ha"
                      f"{'ve' if undefined != 1 else 's'} no Yule distance (its formula divides by 0 for them): SciPy "
                      'gives 0 there, which does not mean the same. measure="jaccard" or "dice" compare such rows.')
        on = " on present / absent (a value above 0 is present)" if present else ""
        print(f"{words} distances between {len(x)} rows from {_columns_used(columns)}{on} (SciPy "
              f'spatial.distance.pdist, metric "{metric}"). 0 means the same; the bigger, the more different.')
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))

    # ------------------------------------------------------------------ NMDS
    @friendly(renamed={"seed": "with_seed"})
    def add_nmds(self: _Same, columns=None, measure="bray-curtis", dimensions=2, tries=20, with_seed=1, show=None) -> _Same:
        """Draw the rows as points on a map where close points are similar rows (NMDS), in new columns.

        table = sdata.get_example("meadow")
        plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
        table.add_nmds(columns=plants)
        columns= is required (the counts of each kind), so that a row number or a temperature is never
        counted as a species.
        Non-metric multidimensional scaling puts each row on a map with dimensions= axes
        (NMDS1, NMDS2) so that the order of the distances on the map follows the order of
        the distances between the rows (measure="bray-curtis", as R vegan::metaMDS). It tries
        at least tries= random starts (with_seed= makes them the same every time), and more, up to
        100, until the best map has been found twice; it keeps the map with the lowest stress
        (Kruskal's stress-1: how badly the map fits). Clarke's (1993) rule of thumb: below 0.05
        excellent, below 0.1 good, below 0.2 usable, above 0.2 hard to trust. The axes have no units; their rotation and signs are
        arbitrary. Rows with an empty cell get empty NMDS cells. measure= takes the measures of
        find_distances_between_rows, "aitchison" for counts that are parts of a whole among them.
        show="numbers" gives back the map as a table instead of adding columns: each row's number in the
        table, its NMDS coordinates and the stress, as vegan::metaMDS gives them.
        """
        step = "add_nmds"
        if show is not None:
            self._check_choice(step, "show", show, ("numbers",))
        example = f'with sdata.get_example("meadow"): table.add_nmds(columns={MEADOW_PLANTS})'
        self._check_choice(step, "measure", measure, list(MEASURES))
        self._check_whole(step, "dimensions=", dimensions, 1, 10, example)
        self._check_whole(step, "tries=", tries, 0, None, example)
        self._check_whole(step, "with_seed=", with_seed, 0, R_SEED_MAX, example)
        columns = self._required_columns(step, columns, example, at_least=1)
        x, keep = self._pattern_matrix(step, columns, least_rows=dimensions + 3)
        self._check_measure(measure, x, columns, step)
        # review of memory batch 3: the NMDS size first, before the distances (R vegdist for "hellinger",
        # "aitchison" and "robust aitchison") are made
        need_memory(step, *_nmds_need(len(x)))
        delta = _distances(x, measure, step)
        if not (delta > 0).any():
            raise SimplydataError("Every row is the same in these columns, so there is nothing to draw.")
        points, stress, repeated = _r_nmds(x, measure, dimensions, tries, with_seed)
        first, most = _nmds_tries(tries)
        if stress < 0.05:
            reading = "excellent"
        elif stress < 0.1:
            reading = "good"
        elif stress < 0.2:
            reading = "usable, but do not read too much into small details"
        else:
            reading = f"hard to trust; try dimensions={dimensions + 1}"
        names = [f"NMDS{i}" for i in range(1, dimensions + 1)]
        print(f"NMDS map of {len(x)} rows from {_columns_used(columns)} ({MEASURES[measure]} distances, {dimensions} "
              f"dimensions): stress = {stress:.3f}, {reading} (Clarke's rule of thumb: below 0.05 excellent, below 0.1 "
              "good, below 0.2 usable, above 0.2 hard to trust).")
        print(f"Method: non-metric multidimensional scaling, run in R: set.seed({with_seed}); vegan::metaMDS("
              f"vegdist(x, {R_DISTANCE[measure]}), k = {dimensions}, try = {first}, trymax = {most}, "
              f"autotransform = FALSE) (Kruskal's stress-1). Added {_list_words(names)}; the axes have no units and "
              "their rotation and signs are arbitrary.")
        biggest = float(np.nanmax(x)) if x.size else 0.0
        if biggest > 9 and not (x < 0).any():  # fix batch "silent wrong answers 2": say what R's default would do
            first_step = "takes square roots and then Wisconsin-standardises" if biggest > 50 else \
                "Wisconsin-standardises"
            print(f"Note: simplydata does not transform the counts (autotransform = FALSE). R vegan::metaMDS(x) "
                  f"with its default autotransform = TRUE first {first_step} them here (the largest value is "
                  f"{_num(biggest)}, above {50 if biggest > 50 else 9}), so its map and stress differ from these.")
        _depth_note(measure, x)
        if not repeated:
            print('Note: the best map was found only once (R: "Best solution was not repeated"), so a better map '
                  f"may exist even after {most} starts.")
        if show == "numbers":
            return self._numbers_table([(n, points[:, i]) for i, n in enumerate(names)], keep, [("stress", stress)])
        return self._with_new_columns(f"add NMDS {', '.join(names)} of {', '.join(map(str, columns))} ({measure})",
                                      [(n, points[:, i]) for i, n in enumerate(names)], keep)

    # ------------------------------------------------------------------ PERMANOVA, ANOSIM, SIMPER
    @friendly(renamed={"method": "test_method", "for_each": "for_each_group_in", "seed": "with_seed"})
    def compare_profiles_of(self: _Same, columns=None, for_each_group_in=None, measure="bray-curtis", permutations=999,
                            with_seed=1, test_method="permanova", show=None) -> _Same:
        """Do the groups really differ in their make-up across many columns (PERMANOVA)?

        table = sdata.get_example("meadow")
        plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
        table.compare_profiles_of(columns=plants, for_each_group_in="grazed")
        columns= is required (the counts of each kind), so that a row number or a temperature is never
        counted as a species.
        Compares whole profiles, such as the counts of all plant species in a plot, between
        the groups in for_each_group_in=. PERMANOVA, as R vegan::adonis2(distances ~ group): R squared
        is the share of the differences between rows (measure= distances, Bray-Curtis by
        default; "aitchison" for counts that are parts of a whole) that the groups explain, and
        pseudo-F compares the differences between groups with those within groups. The p-value
        comes from shuffling the rows permutations= times (with_seed= makes it the same every
        time). It also checks whether the groups differ in spread (vegan::betadisper and
        permutest), because PERMANOVA can then mistake a difference in spread for a difference
        in make-up. Gives back a one-row table. test_method="anosim" gives Clarke's ANOSIM R instead
        (vegan::anosim: from -1 to 1; 0 = groups as different as rows within them, 1 = completely apart,
        below 0 = rows less alike within groups than between them), with
        the same spread check. show="contributions" gives SIMPER (vegan::simper): how much each
        column adds to the Bray-Curtis difference between each pair of groups, one row per pair
        and column, with the permutation p-value of each column from permutations= shuffles (as
        vegan::simper's default): columns with large and variable counts rise to the top even
        when they do not differ, so read it as a description.
        Shuffling is fair only between rows that could change places: when plots of the same field are more alike, the
        p-value can be too small.
        """
        step = "compare_profiles_of"
        example = (f'with sdata.get_example("meadow"): table.compare_profiles_of(columns={MEADOW_PLANTS}, '
                   'for_each_group_in="grazed")')
        self._check_choice(step, "measure", measure, list(MEASURES))
        self._check_choice(step, "test_method", test_method, PROFILE_METHODS)
        if show is not None:
            self._check_choice(step, "show", show, PROFILE_SHOW)
            if test_method != "permanova":
                raise SimplydataError(f'show="contributions" (SIMPER) is a description, not a test, so it does not go '
                                      f'with test_method="{test_method}". Run them one at a time:\n'
                                      f'  table.compare_profiles_of(columns=[...], for_each_group_in=..., test_method="{test_method}")\n'
                                      '  table.compare_profiles_of(columns=[...], for_each_group_in=..., '
                                      'show="contributions")')
            if measure != "bray-curtis":
                raise SimplydataError('show="contributions" (SIMPER, R vegan::simper) splits the Bray-Curtis difference '
                                      f'between groups into its columns; it has no version for measure="{measure}".')
        self._need_name(step, "for_each_group_in=", for_each_group_in, example)
        self._need_columns(for_each_group_in)
        self._check_whole(step, "permutations=", permutations, 1, None, example)
        self._check_whole(step, "with_seed=", with_seed, 0, R_SEED_MAX, example)
        columns = self._required_columns(step, columns, example, at_least=1, leave_out=(for_each_group_in,))
        if for_each_group_in in columns:
            raise SimplydataError(f'"{for_each_group_in}" cannot be both a column to compare and the for_each_group_in= column.\n'
                                  f"For example, {example}")
        x, keep = self._pattern_matrix(step, columns, extra=(for_each_group_in,), least_rows=3)
        self._check_measure(measure, x, columns, step)
        every = self._frame[for_each_group_in].to_list()
        keys = [every[i] for i in np.flatnonzero(keep)]
        order = sorted(set(keys), key=lambda k: (str(type(k)), k))
        a = len(order)
        if a < 2:
            raise SimplydataError(f'{step}() needs at least 2 groups in "{for_each_group_in}"; it found {a}.')
        codes = np.array([order.index(k) for k in keys])
        sizes = np.bincount(codes, minlength=a)
        group_names = _labels_apart(for_each_group_in, order)
        if (sizes < 2).any():
            small = [g for g, s in zip(group_names, sizes) if s < 2]
            raise SimplydataError(f"{step}() needs at least 2 rows in each group; "
                                  f'{_quoted_list(small)} in "{for_each_group_in}" has fewer.')
        n = len(x)
        if n <= a:
            raise SimplydataError(f"{step}() needs more rows than groups.")
        labels = np.array(group_names, dtype=object)[codes]
        if show == "contributions":
            _depth_note(measure, x)
            return self._simper(x, columns, labels, group_names, for_each_group_in, permutations, with_seed)
        groups_text = ", ".join(group_names)
        what = (f'the make-up of {len(columns)} columns ({", ".join(map(str, columns))}) in each "{for_each_group_in}" '
                f"({groups_text})")
        if test_method == "anosim":
            from .community_r import anosim

            result = anosim(x, measure, labels, permutations, with_seed)
            r, p = result["r"], result["p"]
            print(f'ANOSIM R = {_num(r)} (the ANOSIM statistic, not R squared) for the groups of "{for_each_group_in}" ({groups_text}): R runs from -1 to 1 '
                  "and is usually between 0 and 1; 0 means the groups are as different as the rows within them, 1 that "
                  "they are completely apart, and below 0 that rows are less alike within groups than between them "
                  f"({MEASURES[measure]} distances over {_columns_used(columns)}, ranked; {permutations} permutations).")
            print(_permutation_p_sentence(
                p, permutations, "the groups did not differ in make-up (rows no more alike within groups than between "
                "them)", "an ANOSIM R this big or bigger", "that the groups have the same make-up"))
            print(f"Test: ANOSIM (analysis of similarities, Clarke 1993), run in R: set.seed({with_seed}); "
                  f"vegan::anosim(distances, {for_each_group_in}, permutations = {permutations}) with distances = "
                  f"vegan::{MEASURE_R[measure]}.")
            print("This does not show which columns differ, or whether the groups differ in spread rather than "
                  "centre (see the spread check).")
        else:
            result = _r_permanova(x, measure, labels, permutations, with_seed)
            f, r2, p = result["f"], result["r2"], result["p"]
            print(f'The groups of "{for_each_group_in}" ({groups_text}) explain {_pct(r2)} of the differences between the '
                  f"rows (R squared = {_num(r2)}; {MEASURES[measure]} distances over {_columns_used(columns)}; pseudo-F "
                  f"= {_num(f)}, from {permutations} permutations).")
            print(_permutation_p_sentence(p, permutations, "the groups truly had the same make-up",
                                          "a difference in make-up this big or bigger",
                                          "that the groups have the same make-up"))
            print(f"Test: PERMANOVA (permutational analysis of variance on distances), run in R: set.seed({with_seed}); "
                  f"vegan::adonis2(distances ~ {for_each_group_in}, permutations = {permutations}) with distances = "
                  f"vegan::{MEASURE_R[measure]}.")
        spread_f, spread_p, z = result["spread_f"], result["spread_p"], result["distances"]
        spreads = [float(z[codes == g].mean()) for g in range(a)]
        print("Spread check: the average distance to the group centre is "
              f"{_list_words(f'{_num(s)} in {g}' for g, s in zip(group_names, spreads))} (as vegan::betadisper and "
              f"permutest: F = {_num(spread_f)}, {_p_shown(spread_p)}).")
        if spread_p < 0.05:
            print(f"Note: the groups differ in spread, and {'ANOSIM' if test_method == 'anosim' else 'PERMANOVA'} can then "
                  "mistake a difference in spread for a difference in make-up. Look at a picture (table.add_nmds(columns=[...])) "
                  "before reading the result.")
        _depth_note(measure, x)
        if test_method == "anosim":
            row = {"test": "ANOSIM", "what it compares": what, "distance": MEASURES[measure],
                   "statistic name": "ANOSIM R", "statistic": float(r), "p-value": float(p)}
        else:
            row = {"test": "PERMANOVA", "what it compares": what, "distance": MEASURES[measure],
                   "statistic name": "pseudo-F", "statistic": float(f), "degrees of freedom 1": float(a - 1),
                   "degrees of freedom 2": float(n - a), "R squared": float(r2), "p-value": float(p)}
        row.update({"permutations": int(permutations), "spread check F": float(spread_f),
                    "spread check p-value": float(spread_p)})
        for g, s, size in zip(group_names, spreads, sizes):
            row[f"count in {g}"] = int(size)
            row[f"distance to centre in {g}"] = s
        return self._result_table(row)

    def _simper(self, x, columns, labels, group_names, group_column, permutations, with_seed):
        """SIMPER (R vegan::simper(permutations = permutations), as vegan's default 999 gives a p-value for each
        column; fix batch "silent wrong answers 2": permutations= was dropped before): one row per pair of groups
        and column, largest first."""
        from .community_r import simper

        found = simper(x, labels, columns, permutations, with_seed)
        data = {"first group": [], "second group": [], "column": [], "average contribution": [],
                "standard deviation": [], "ratio": [], "average in first group": [], "average in second group": [],
                "cumulative share": [], "p-value": []}
        print(f'SIMPER: how much each column adds to the average Bray-Curtis difference between each pair of '
              f'groups of "{group_column}" (R set.seed({with_seed}); vegan::simper(x, {group_column}, permutations = '
              f"{permutations})); the columns that add most, with what each adds to the average difference (out of "
              "1) and its permutation p-value:")
        for pair, t in found.items():
            # vegan names each pair "first_second"; group names may hold "_" themselves
            first, _, second = pair.partition("_")
            for g in group_names:
                if pair.startswith(f"{g}_") and pair[len(g) + 1:] in group_names:
                    first, second = g, pair[len(g) + 1:]
                    break
            top = ", ".join(f'"{c}" ({a:.3f}, {_p_shown(p)})'
                            for c, a, p in zip(t["column"][:3], t["average"][:3], t["p"][:3]))
            print(f"  {first} and {second}: {top}")
            for i, c in enumerate(t["column"]):
                data["first group"].append(first)
                data["second group"].append(second)
                data["column"].append(c)
                data["average contribution"].append(float(t["average"][i]))
                data["standard deviation"].append(float(t["sd"][i]))
                data["ratio"].append(float(t["ratio"][i]))
                data["average in first group"].append(float(t["ava"][i]))
                data["average in second group"].append(float(t["avb"][i]))
                data["cumulative share"].append(float(t["cumsum"][i]))
                data["p-value"].append(float(t["p"][i]))
        print(f"The p-value of a column is the share of {permutations} shuffles of the groups in which its average "
              "contribution was as big or bigger (vegan::simper's p).")
        print("Note: SIMPER mixes a difference between groups with how variable a column is: columns with large and "
              "variable counts rise to the top even when they do not differ, and its p-values can mislead for the "
              "same reason (Warton, Wright & Wang 2012). Check them one by one (compare_averages_of), and use "
              "compare_profiles_of without show= for the test.")
        print('The table given back also has each column\'s "ratio": the average contribution over its standard '
              "deviation; a column that adds steadily has a ratio above 1.")
        return self._new_table(nw.from_dict(data, backend=self._frame.implementation))
