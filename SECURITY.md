# Security and privacy

simplydata is used on sensitive data, such as patient records and surveillance data. It is built so that this
data never leaves your computer.

## What simplydata promises

- **No data is sent anywhere.** simplydata has no telemetry, no analytics, no update checks and no crash reports.
  It never uploads, sends or logs your data.
- **The only network use is one you ask for.** `sdata.table("https://...")` downloads the table at a web address
  you give: one GET request with the address, the program name "simplydata" and the usual technical headers, and
  none of your data. It is followed on only to another https address (or http from http), never from https down
  to http, to ftp or to a file. Like other programs, it uses the proxy set on your computer, if any. Every other
  word, including the ones that run R, works fully offline.
- **R stays offline too.** The R code simplydata runs never downloads, installs a package or writes a file, and
  `simplydata._r.r_call()` refuses R code that names a known network, install or file-writing function. This is a
  check of simplydata's own R code, not a sandbox: R also runs your own `.Rprofile` and the start-up code of the R
  packages, which simplydata does not control. R draws into nothing, never into an `Rplots.pdf` file.
- **R's .rds files are opened by R itself.** `sdata.table("results.rds")` lets R's own readRDS read the file where
  it is: nothing is copied, and an .rds web address is not downloaded. Before R 4.4.0, reading an .rds file could
  run code hidden in it (CVE-2024-27322); R Core's statement asks users to use only R code and data from trusted
  sources. Open only .rds files you trust. R 4.4.0 or newer closes the known hole, and simplydata refuses older R.
- **Files are written only where you ask:** `table.save(...)`, `chart.save(...)`, `numbers.save(...)` and `save_as=`.
  `sdata.start_30_days()` also keeps the dates of your learning days (no data) in `.simplydata/progress.json` in your
  home folder (the environment variable `SIMPLYDATA_PROGRESS_FILE` chooses another file).
- **These jobs also put a file with your data in a temporary place:**
  - `chart.show_in_web_page()` in a script writes the web page, with the numbers drawn and the columns shown when
    pointing, to `simplydata_chart_....html` in your computer's temporary folder, so that your browser can open it.
    **simplydata does not delete this file.** It prints where the file is: delete it when you no longer need it. (In a
    notebook no such file is written; the page is kept in the notebook.)
  - While `table.save()` writes a file, the unfinished file lies in a folder of its own beside the target (its name
    begins with `.simplydata-`); it is removed as soon as the save ends, also after an error. If it cannot be removed,
    simplydata prints where it is. Such a folder can also stay behind if the computer or Python is stopped in the
    middle; it may hold rows of your table, so delete it.
  - Saving an Excel file: openpyxl, which writes it, puts a copy of the sheet in the temporary folder and deletes it
    when the file is saved.
  - An SPSS file read from a web address is put in a temporary folder for the moment pyreadstat reads it, then deleted.
  - An SQL query (`run_sql`) too big for the memory: DuckDB puts parts of the data in a folder named `.tmp` in the
    folder you work in, and deletes it when the query is done.
  - R keeps a session folder in your temporary folder, which R removes when Python ends normally.

  If the computer or Python is stopped in the middle of such a job, its file can stay behind.
- **What simplydata prints goes to your own screen.** The list of packages printed at the end of a script, and
  `sdata.show_packages_used()`, name packages, versions and references only, never a value, a column name or a
  group from your tables.

These promises are checked by automatic tests on every change:
[tests/test_privacy.py](tests/test_privacy.py) scans the source for network code and for R code that names a
network, install or file-writing function, and [tests/conftest.py](tests/conftest.py) runs the whole test suite
with Python's outgoing network connections and name lookups blocked (code outside Python, such as R, is covered by
the scans and by a proxy that leads nowhere).

The packages simplydata uses (pandas, Polars, NumPy, SciPy, statsmodels, matplotlib, seaborn, R and its packages)
keep their own caches, such as matplotlib's list of fonts. None of them sends your data anywhere when used through
simplydata.

## Supported versions

Security and privacy fixes go into the latest release. Please update to it:
`pip install --upgrade simplydata` (in the full conda environment too). A conda-forge package is coming soon.

## Reporting a problem

If you find a way in which simplydata could leak data, or any other security problem, please report it privately:
use the **"Report a vulnerability"** button on the
[Security tab](https://github.com/bioforkgithub/simplydata/security) of the GitHub repository. Please do not open a
public issue for it.

Never include real patient or other sensitive data in a report or an issue: a few made-up rows that show the
problem are enough. You will get an answer as soon as possible, and the fix will be released with a note in
[CHANGELOG.md](CHANGELOG.md).
