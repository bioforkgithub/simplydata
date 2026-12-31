# Maintaining simplydata

This note is for the people who keep simplydata working as pandas, NumPy, SciPy, statsmodels,
matplotlib, seaborn and Polars change. [GOVERNANCE.md](GOVERNANCE.md) says who decides what.

## What the maintenance automation does and does not do

Dependabot, the weekly checks (oldest and upcoming versions, the weekly notebook run) and the
warning issues run only on GitHub's servers, against simplydata's own code and its public test
data. They are not part of the installed package: nothing of them is on a user's computer. The
warning issues contain only package versions and test names. The workflows upload nothing but
their own build artifacts (the package, the rebuilt documents, test reports). The package
itself never contacts any server, sends no telemetry and has no update check, and the tests
block the network on every run.

## How a release works

1. All work reaches `main` through a pull request. `main` is protected: the 10 checks of
   `.github/workflows/tests.yml` (Windows, macOS and Linux on Python 3.11 to 3.13 with R, and
   Linux without R) must pass, and the branch must be up to date.
2. Raise the version in `src/simplydata/__init__.py` and add the changes to `CHANGELOG.md` in
   the same pull request. Rebuild the manual, the dictionary and the 30-day guide
   (`python docs/make_manual.py`) so the PDFs match the release.
3. Check that private vulnerability reporting is on in the repository settings on GitHub: `SECURITY.md` sends people to
   its **"Report a vulnerability"** button, which is not there while the setting is off.
4. After the merge, publish a release on GitHub with the tag `vX.Y.Z`.
   `.github/workflows/publish.yml` then builds the package and uploads it to PyPI. It stops before it builds when the tag
   is not the version in `src/simplydata/__init__.py`.
5. Release on conda-forge at the same time, with the same version. There is no conda-forge
   feedstock yet: the recipe is still in review (conda-forge/staged-recipes pull request
   #35769). Once the feedstock exists, the conda-forge bot will follow PyPI by itself: after
   each PyPI upload it opens a pull request on the feedstock; check that its requirements match
   the ranges in `pyproject.toml`, then merge it.

## Draft pull requests: quick checks first, the full set last

Open every pull request as a **draft** and mark it **ready for review** when the work is done.

- While a pull request is a draft, each push runs only the quick checks: `test (ubuntu-latest,
  3.12)` with R, `test-without-r` and `oldest-versions`. The other 8 jobs of `tests.yml` are not
  made at all, and the docs rebuild (`plan`, `examples`, `manual`, `report`, `rebuild`, when the
  pull request changes the rebuild) is skipped.
- Marking it ready for review, and every push to a pull request that is not a draft, runs the
  full set: all 9 operating system and Python jobs, `test-without-r`, `oldest-versions` and,
  where it applies, the docs rebuild. Pushes to `main` and the weekly runs always run everything.
- **Never merge without the full set passing on the head commit.** GitHub counts a skipped job
  as passed for a required check, so look at the run of the `ready_for_review` (or later) event
  for the head commit and check that all of its jobs ran and passed. A draft cannot be merged,
  so the skipped jobs of a draft run never let a merge through on their own.

## How CI runs the tests quickly

- The tests run in parallel inside each job with pytest-xdist (`python -m pytest -q -n auto
  --dist loadgroup`): one worker process per processor of the runner (2 on macOS, whose runners
  have 7 GB of memory for 3 processors). Every worker has its own temporary folder and jedi
  cache (`tests/conftest.py`), so no two workers write the same file. Each worker runs the tests
  in a different order, so a test must not leave R's session changed: a test that attaches an R
  package detaches it again (an attached EnvStats hides R's `predict()`). A test that must share
  a worker with others gets `@pytest.mark.xdist_group("name")`. On your own computer
  `python -m pytest -q` (one process) still works and runs exactly the same tests.
- pip's downloads are cached by `actions/setup-python` (keyed on `pyproject.toml`).
- The installed R packages are cached for a week per system and R version; the key also holds
  a hash of the R package list, which CI reads from one place, the `env` of the test job in
  `tests.yml` (`tests/test_r_bridge.py` checks it holds every package of `tests/conftest.py`).
  A change to the list starts a fresh library. On a cache hit only the
  missing packages are installed, and every package is still loaded (`library()`) before the
  tests run, so a package that does not load fails the install step.

## The supported version ranges

Every dependency in `pyproject.toml` has a range such as `pandas>=3.0.6,<4`.

- The **lower bound** is the oldest release that is tested.
  `.github/workflows/oldest-versions.yml` installs the oldest release each range allows (uv's
  `--resolution lowest-direct`) and runs the tests without R on Python 3.11, for every pull
  request.
- The **upper bound** is the next major release, which nobody has tested yet. It keeps an
  untested release from reaching users by itself.
- `tests/test_dependency_ranges.py` fails if a dependency has no lower or no upper bound.
- Polars and pyarrow are required (since the tables phase, 2026-11-25), because several table
  words run on Polars for every table so that pandas and Polars tables give one answer. The
  `[fast]` extra is kept empty, like `[stats]`, so old install lines still work. A conda-forge
  recipe must list `polars` and `pyarrow` under `run` with the same ranges.
- narwhals: `src/simplydata/_narwhals_mend.py` widens narwhals' pandas datetime pattern
  (`narwhals._pandas_like.utils.PATTERN_PD_DATETIME`) when simplydata is imported, so pandas zone names
  with `_`, `-`, `+` or digits (`America/New_York`) are read as dates; it switches itself off when narwhals
  reads those names itself. `tests/test_time_zone_names.py` fails if narwhals moves that pattern. When a
  fixed narwhals is the lowest supported release, delete the module and its import.

## The warning issues

`.github/workflows/upcoming-versions.yml` runs every Monday (and by hand from the Actions tab).
It installs the newest releases **and pre-releases** of pandas, NumPy, SciPy, statsmodels,
matplotlib, seaborn, Polars, plotly and SymPy, ignoring the upper bounds on purpose, and runs the tests
without R.

- If tests fail, it opens one issue, **"Upcoming package versions break simplydata"**, or
  updates it if it is open already. The issue lists the versions tried and the failing tests,
  with a link to the run.
- When a later run passes, it comments on the issue and closes it.

How to read it: a failure on a **pre-release** (`3.0.0rc1`, `2.0.0b2`) is an early warning;
there is time, and the package may still change its mind. A failure on a **final release**
inside the current ranges reaches users now and comes first. Read the release notes of the
package for the change that broke the test.

The weekly notebook run in [simplydata_tests](https://github.com/bioforkgithub/simplydata_tests)
works the same way: on a failure it opens or updates the issue **"Weekly notebook run found new
differences"** there, with the new FAILs.

## The Dependabot pull requests

`.github/dependabot.yml` opens at most two update pull requests a week: one with every Python package update
of the week and one with every GitHub Actions update (minor, patch and major together), so the full test matrix
runs once a week instead of once per package:

- **If all checks pass,** merge.
- **If a major release breaks a word,** fix the word first (see below), in the same pull request or a new one.
  A major release may also need a range widened by hand (for example `pandas>=3.0.6,<4` to `pandas>=3.0.6,<5`).

## How to fix a broken word

1. **Find the failing test** in the warning issue or the check log, and run only that test on
   your machine: `python -m pytest -q tests/test_x.py::test_name`.
2. **Find the pass-through call** in `src/simplydata` that the word makes to pandas, SciPy,
   statsmodels or the other package, and read the package's release notes for what changed
   (a renamed argument, a new default, a removed function).
3. **Adjust the call** so the word asks the package for the same thing as before, for example
   with the new argument name, or with a small branch on the package version when both the old
   and the new release are in the range.
4. **Add a test** that would have caught the change, with the reference value from the parent
   package or R written in the test.
5. **Never add simplydata's own computation** to work around the change. simplydata passes the
   work to the parent package; if the package no longer gives the answer, say so to the user in
   plain words and open an issue, and do not compute it ourselves.

## The memory guard (for words that can grow with all pairs of rows)

Some calculations grow with the square of the rows (a distance for every pair of rows, a cross
join, an outer product) or with rows x resamples (the bootstrap, shuffling). On a big table they
can fill the memory and freeze the computer. `src/simplydata/_memory_guard.py` keeps that from
happening; the parent package still does all the maths.

1. **Resampling:** pass `batch=batch_for(n)` to every SciPy `stats.bootstrap`,
   `permutation_test`, `monte_carlo_test`, `PermutationMethod`, `MonteCarloMethod` and
   `BootstrapMethod` call (n = the values resampled). A batch holds a few hundred MB at most. SciPy
   draws the same random values in the same order whatever the batch, so the answer does not
   change; the tests in `tests/test_memory_guard.py` pin that for every word. The exceptions:
   - a bootstrap of two or more separate (not paired) samples draws each batch sample by sample,
     so smaller batches would change the draws: give it `batch=` the number of resamples, and
     call `need_memory` for that one batch;
   - Fisher's random tables (`fisher_exact` with `MonteCarloMethod`): SciPy tells one table from
     a batch of tables by size, so every batch must hold more cells than the total count: use
     `batch_for_tables(n_resamples, cells, total)`;
   - a statistic that is a vector worked out one resample at a time (`explain(interval_by=
     "bootstrap")`): a split BCa jackknife can move an end in the last bit, so pass `batch=None`
     when `batch_for(n)` covers both the rows and the resamples (bit for bit), and say that big
     tables are the same to about 1e-15.
2. **All pairs:** call `need_memory(step, bytes_needed, what, instead)` before the big
   allocation, with an estimate from `pairs(n, m)` or `pair_bytes(n, m, bytes_per_pair,
   copies)`. It refuses with a plain sentence above the limit of one word (2 GB of working
   memory, 1 GB = 1,000,000,000 bytes) or above half of the memory free now (on Linux, of what a
   container allows), whichever is smaller. So a big job can run on one computer and stop on
   another; the answers never change. `what` names what was to be made with the rows or pairs, and `instead` gives the way
   out. R words pass the R-side estimate. An extra that is not the answer (such as the
   silhouette width) may be skipped with a sentence instead.
3. **The guard test:** `tests/test_no_unguarded_all_pairs.py` reads the source and fails for a
   new call that can grow this way unless the call has `batch=batch_for(...)` or `need_memory(`
   is called on an earlier line of the same function. It also reads R code by the R function
   names (any string that is not a sentence for people). Places not guarded yet are in its
   `ALLOWLIST` with a one-line reason; the list only shrinks.

4. **R words (memory batch 3):** R runs inside the Python process through rpy2, with no memory
   cap of its own, so an R word that works on all pairs of rows calls `need_memory` with R's own
   working memory before R is asked anything (before `r_call`). The bytes per pair of rows for
   each R calculation are in `R_BYTES_PER_PAIR` in `src/simplydata/table/community_r.py`
   (Moran's I: `MORAN_BYTES_PER_PAIR` in `places_r.py`). They were measured as the peak of R's
   own memory (`gc()` "max used") at two sizes, after a small first run had loaded the packages,
   and each number is above both the growth per pair and the whole peak per pair at the larger
   size. When a new R package version or a new R calculation comes in, measure again the same way
   (`gc(reset = TRUE)`, run, `gc()[, 6]`) and keep the numbers above what R takes;
   `tests/test_memory_guard_r.py` checks in a fresh process that a word stays below its estimate.
   `community_r.distance_code()` checks vegdist's own share, so every R word that builds vegan
   distances checks at least that; a word whose R calculation takes more (NMDS, PERMANOVA, db-RDA
   through `model_call(..., rows=)`) checks its own, bigger estimate before the distances are made
   and before `need_r`. The sentence names the size and the way out: `keep_fewer()` gives a
   `table.keep_random_rows(...)` call with a number of rows that fits. Never switch to a lighter
   method by yourself when it changes the answer: Moran's I suggests `nearest=8` in the sentence
   but does not use it. The silhouette width of `add_clusters` is an extra figure, so it is left
   out with a note (`silhouette_left_out`); when it is the answer (`how_many="automatic"`,
   `show="silhouette"`) the word refuses before any R call (`need_silhouette_room`).

5. **Python words (memory batch 2):** each Python word that works on all pairs of rows (or
   makes a table of rows x rows, a cross join, every combination of values, or repeated rows)
   calls `need_memory` with its own working memory before the big step. The bytes are kept next
   to each word as named numbers (`PAIR_BYTES`, `SQUARE_BYTES_PER_CELL` and
   `YULE_BYTES_PER_CELL` in `table/patterns.py`, `CELL_BYTES` in `table/nearest_words.py`,
   `THEIL_SEN_BYTES_PER_PAIR` in `_trend_season.py`, `CROSS_BYTES_PER_CELL`,
   `COMBINATION_BYTES_PER_CELL`, `REPEAT_BYTES_PER_ROW`/`_PER_CELL`, `HEATMAP_*`,
   `TREE_BYTES_PER_PAIR` in `words/community_charts.py`, and the others in the file of their
   word). They were measured as the growth of the process's peak memory for the whole word (the
   C code of SciPy and Polars is not seen by tracemalloc) on pandas and Polars tables at two
   sizes, and each number is above what was measured; measure again the same way when a parent
   package changes. `rows_that_fit(bytes, per="pair" | "cell" | "row")` and `keep_fewer(...)` in
   `_memory_guard.py` give the `table.keep_random_rows(...)` number for the sentence. When the
   check is in a helper, write `need_memory(step, *helper(...))`, so the guard test sees it.
   Build result tables straight from NumPy (a column per NumPy array), never a Python float
   per cell: the same numbers in a third of the memory (tests/test_memory_guard_python.py
   pins both). Two limits are about time, not memory, and are plain numbers with a BASIS
   entry: `PASSING_BABLOK_MOST_ROWS` (10,000) and `SMOOTH_SURFACE_MOST_POINTS` (5,000).

Users raise the limit for a session with `sdata.use_memory_up_to(gigabytes=8)` (and put back
2 GB with `sdata.use_memory_up_to()`); the answers never change.

## How to widen a version range

1. Change the upper bound in `pyproject.toml` (for example `numpy>=2.1,<3` to
   `numpy>=2.1,<4`), usually in a Dependabot pull request.
2. Let the 10 checks run: they install the newest release. Fix any broken word as above.
3. If a word needs a newer release than the lower bound, raise the lower bound, and check that
   the oldest-versions check passes.
4. Mention the new range in `CHANGELOG.md`, and match it in the conda-forge recipe (the
   feedstock, once it exists) at the next release.
