import os

import matplotlib

matplotlib.use("Agg")

# The test run is a script that uses many words: no list of packages at its end (tests/test_cite.py checks it in
# scripts of its own)
os.environ.setdefault("SIMPLYDATA_NO_CITE_LIST", "1")

import socket

# ---------------------------------------------------------------- privacy: no test may reach the network
# simplydata promises that it never sends data anywhere (README, "Privacy"; tests/test_privacy.py). This guard is
# switched on before simplydata is imported and stays on for the whole run: every outgoing connection and every
# name lookup is refused and recorded, and a test that tried one fails, even if the code under test caught the
# error. Only tests marked @pytest.mark.network (reading a table from a web address the user gives) may connect,
# and only to a local server on this computer (127.0.0.1). The guard sees Python's own sockets. Code outside Python
# (R, C or Rust libraries) is not seen by it: R gets a proxy that leads nowhere (port 9 on this computer),
# simplydata._r.r_call() refuses R code that names a network function, and tests/test_privacy.py scans every R
# code string for them.
DEAD_PROXY = "http://127.0.0.1:9"
for _name in ("http_proxy", "https_proxy", "ftp_proxy", "all_proxy"):
    os.environ[_name] = os.environ[_name.upper()] = DEAD_PROXY
os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1,localhost"

# ---------------------------------------------------------------- parallel runs (pytest-xdist; CI: pytest -n auto)
# Each worker process gets a temporary folder of its own, so code that writes a fixed name in the temporary folder
# (the manual's examples save tempfile.gettempdir()/"marks.png", "marks_mpl.png" and "growth.gif") never meets the
# same file of another worker running at the same time. Set before R, rpy2 or any helper process starts, so they
# inherit it. pytest's own tmp_path folders are given to each worker by pytest-xdist and are not affected. A run
# without -n (no PYTEST_XDIST_WORKER) is unchanged.
if os.environ.get("PYTEST_XDIST_WORKER"):
    import tempfile

    _OWN_TEMP = os.path.join(tempfile.gettempdir(),
                             f"simplydata-tests-{os.environ['PYTEST_XDIST_WORKER']}-{os.getpid()}")
    os.makedirs(_OWN_TEMP, exist_ok=True)
    for _name in ("TMPDIR", "TEMP", "TMP"):
        os.environ[_name] = _OWN_TEMP
    tempfile.tempdir = _OWN_TEMP
    # jedi (tests/test_editor_completion.py) keeps parsed files as pickles in one folder per user, written without
    # a lock (parso's cache): each worker gets its own folder, so no worker reads a pickle another is still writing
    # (PR #79: "EOFError: Ran out of input" in parso/cache.py when the workers shared ~/.cache/jedi).
    try:
        import jedi.settings
    except ImportError:
        pass
    else:
        jedi.settings.cache_directory = os.path.join(_OWN_TEMP, "jedi")

NETWORK = {"loopback allowed": False, "attempts": []}
_LOOPBACK = {"127.0.0.1", "::1", "localhost"}


class NetworkBlocked(RuntimeError):
    """Not an OSError, so that "except OSError" in the code under test cannot hide it (it is recorded anyway)."""


def _check(what, address):
    if not (isinstance(address, tuple) and address):
        return  # a local (Unix) socket: not the network
    host, port = str(address[0]).lower(), (address[1] if len(address) > 1 else None)
    if host in _LOOPBACK and port != 9 and NETWORK["loopback allowed"]:
        return
    NETWORK["attempts"].append(f"{what} {address!r}")
    raise NetworkBlocked(f"the tests do not allow network access: {what} {address!r}")


_real_connect, _real_connect_ex, _real_sendto = socket.socket.connect, socket.socket.connect_ex, socket.socket.sendto
_real_getaddrinfo = socket.getaddrinfo


def _guarded_connect(self, address):
    _check("connect to", address)
    return _real_connect(self, address)


def _guarded_connect_ex(self, address):
    _check("connect to", address)
    return _real_connect_ex(self, address)


def _guarded_sendto(self, data, *rest):
    _check("send to", rest[-1] if rest else None)
    return _real_sendto(self, data, *rest)


def _guarded_getaddrinfo(host, port, *args, **kwargs):
    name = host.decode() if isinstance(host, bytes) else host
    if name is not None and str(name).lower() not in _LOOPBACK:
        NETWORK["attempts"].append(f"look up {name!r}")
        raise NetworkBlocked(f"the tests do not allow network access: look up {name!r}")
    return _real_getaddrinfo(host, port, *args, **kwargs)


def _guarded_sendmsg(self, buffers, *rest):
    _check("send to", rest[-1] if len(rest) >= 3 else None)
    return _real_sendmsg(self, buffers, *rest)


def _guard_lookup(real):
    def lookup(host, *args, **kwargs):
        name = host[0] if isinstance(host, tuple) else host  # getnameinfo((address, port), flags)
        name = name.decode() if isinstance(name, bytes) else name
        if name is not None and str(name).lower() not in _LOOPBACK:
            NETWORK["attempts"].append(f"look up {name!r}")
            raise NetworkBlocked(f"the tests do not allow network access: look up {name!r}")
        return real(host, *args, **kwargs)
    return lookup


_real_sendmsg = socket.socket.sendmsg if hasattr(socket.socket, "sendmsg") else None
socket.socket.connect, socket.socket.connect_ex, socket.socket.sendto = (
    _guarded_connect, _guarded_connect_ex, _guarded_sendto)
if _real_sendmsg is not None:
    socket.socket.sendmsg = _guarded_sendmsg
socket.getaddrinfo = _guarded_getaddrinfo
# a name lookup is itself a way to send something out (a lookup of "<value>.example.org")
for _lookup in ("gethostbyname", "gethostbyname_ex", "gethostbyaddr", "getnameinfo"):
    setattr(socket, _lookup, _guard_lookup(getattr(socket, _lookup)))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

from simplydata import _errors  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line("markers", "network: reads a table from a local web server on 127.0.0.1 (the only "
                                       "network use simplydata has: a web address the user gives)")


@pytest.fixture(autouse=True)
def no_network(request):
    """Every test runs without network access; a test marked network may reach 127.0.0.1 only. A test that tried
    to connect anywhere else fails here, even if the code it ran caught the error."""
    NETWORK["loopback allowed"] = request.node.get_closest_marker("network") is not None
    before = len(NETWORK["attempts"])
    yield
    NETWORK["loopback allowed"] = False
    tried = NETWORK["attempts"][before:]
    if tried:
        pytest.fail("This test tried to reach the network, which simplydata never does:\n  " + "\n  ".join(tried),
                    pytrace=False)


@pytest.fixture(autouse=True)
def progress_in_a_temporary_file(tmp_path, monkeypatch):
    """sdata.start_30_days() and sdata.show_today() keep their progress in a temporary file, never in the home folder."""
    monkeypatch.setenv("SIMPLYDATA_PROGRESS_FILE", str(tmp_path / "simplydata_progress" / "progress.json"))
    yield


@pytest.fixture(autouse=True)
def fresh_old_name_notes():
    """Each test starts like a new session: an old name prints its note again the first time."""
    _errors._NOTED.clear()
    yield


@pytest.fixture(autouse=True)
def fresh_script_look():
    """Each test starts like a new script: sdata.use_style(...) and sdata.use_colours(...) in one test (or in a help
    example it runs) never change the charts of the next."""
    from simplydata import _style

    _style.SCRIPT.clear()
    yield
    _style.SCRIPT.clear()


def example_frame(name):
    """The practice table read straight from its file by pandas, for the reference side of a comparison.

    sdata.get_example(name) gives a simplydata table (since 0.3.0); a test that checks a word against pandas,
    NumPy, SciPy or statsmodels reads the same file here with pandas itself, so the reference does not go
    through simplydata at all. The date columns are read as dates and the text columns (the lab's "007") as text,
    as sdata.get_example reads them.
    """
    from importlib.resources import files

    from simplydata.data import DATE_COLUMNS, TEXT_COLUMNS

    with (files("simplydata.data") / f"{name}.csv").open("r", encoding="utf-8") as fh:
        text = {column: str for column in TEXT_COLUMNS.get(name, [])}
        return pd.read_csv(fh, parse_dates=DATE_COLUMNS.get(name, False), dtype=text or None)


@pytest.fixture
def marks():
    """A small class-marks table used by many tests."""
    rng = np.random.default_rng(1)
    names = ["Asha", "Ben", "Chen", "Dina"]
    rows = []
    for test in (1, 2, 3):
        for cls in ("A", "B"):
            for name in names:
                rows.append({"name": name, "class": cls, "test": test,
                             "marks": float(rng.integers(30, 100)), "height": float(rng.normal(150, 8))})
    return pd.DataFrame(rows)


# The R packages simplydata's words call (CI installs the same list: .github/workflows/tests.yml)
R_PACKAGES = ("survival", "vegan", "mice", "lme4", "betareg", "pscl", "car", "effectsize", "emmeans", "pbkrtest",
              "lmerTest", "afex", "geepack", "sandwich", "performance", "mgcv", "MASS", "nnet",
              "tseries", "urca", "lomb", "trend", "forecast", "changepoint",
              "pwr", "Exact", "exact2x2", "nortest", "BSDA", "rstatix", "DescTools", "FSA", "PMCMRplus",
              "multcompView", "TOSTER", "presize", "epiR", "pROC", "irr", "psych", "BlandAltmanLeh", "ppcor", "cocor",
              "outliers", "EnvStats",
              # Krippendorff's alpha (irr::kripp.alpha weights the pairs wrongly for 3 or more raters)
              "icr",
              # S3a-2 (lines and curves)
              "drc", "segmented", "smatr", "mcr", "quantreg", "deming",
              # S3a-3 (checking and comparing)
              "nlme", "glmnet", "boot", "lmtest", "AICcmodavg",
              # S3b-3 (survival and person-time)
              "cmprsk", "adjustedCurves", "riskRegression", "KMsurv", "survRM2",
              # S3b-1 (combining studies): metafor (with its data package metadat); meta for the reliability study
              "metafor", "metadat", "meta",
              # S3b-2 (planning a study): gsDesign, powerSurvEpi and pwrss (pwrss is CRAN only, like presize)
              "gsDesign", "powerSurvEpi", "pwrss",
              # S3c-1 (communities and resistomes): zero replacement and log ratios; MCA; silhouettes and LDA
              "zCompositions", "compositions", "ca", "cluster", "MASS",
              # S3c-2 (hidden factors): GPArotation (the rotations of psych::fa) and lavaan; psych is listed above
              "GPArotation", "lavaan",
              # S3c-3 (directions, places and extremes): Rayleigh, Moran's I (sf for the places), variogram, extremes;
              # ismev, sp and ape for the reliability study (Port Pirie, rain, meuse; ape::Moran.I as a check)
              "circular", "spdep", "sf", "gstat", "extRemes", "ismev", "sp", "ape",
              # S3c-4 (small additions): Storey's q-values and the local false discovery rate (Bioconductor, installed
              # with BiocManager; see .github/workflows/tests.yml)
              "qvalue",
              # S3d-2 (epidemiology and cause and effect): weighting, matching and balance tables; pooled correlations
              # after multiple imputation; epitools for the reliability study (standardised rates)
              "WeightIt", "MatchIt", "cobalt", "miceadds", "epitools",
              # S3d-1 (planning and surveys): randomisation lists (blockrand, CRAN only), design tables, surveys
              "blockrand", "agricolae", "survey",
              # S3d-3 (Bayesian methods): Bayes factors. rstanarm, rstan and posterior (Bayesian models) are checked
              # by their own tests (tests/test_s3d3_bayesian.py needs_rstanarm), so a missing rstanarm skips only them
              "BayesFactor",
              # data-and-fixes: the reliability study reads the tables of GPL and LGPL R packages from the installed
              # packages instead of stored copies (validation/r_data.py): AER (NMES1988), alr4 (galtonpeas), HH
              # (ProfChal) and mediation (jobs, the JOBS II records)
              "AER", "alr4", "HH", "mediation",
              # reliability study only (validation/cases_underneath_signals.py): gsignal (envelopes, windows, filters),
              # control (steady gain, step response) and pracma
              "gsignal", "control", "pracma",
              # families for 100 %: reliability study only: signal (FIR filters), nleqslv (system solvers), cubature
              # (areas and volumes) and lpSolve (pairing)
              "signal", "nleqslv", "cubature", "lpSolve",
              # statsmodels batches 1 and 4: tests only: fitdistrplus (gofstat's chi-square of a fitted distribution),
              # statmod (tweedie() for the Tweedie GLM) and VGAM (generalised Poisson, truncated and zero-inflated
              # counts); NADA (ros) is archived on CRAN, so its check runs only where it is installed
              "fitdistrplus", "statmod", "VGAM",
              # statistics book chapter 3: reliability study only: goftest (the Anderson-Darling statistic of a
              # fitted lognormal)
              "goftest",
              # book gaps, batch A: robust tests on trimmed averages (WRS2::t1way, lincon, yuend)
              "WRS2",
              # book gaps, batch B: within-subject error bars (Rmisc::summarySEwithin)
              "Rmisc",
              # book gaps, batch C: polychoric and polyserial correlations (polycor::polychor, polyserial)
              "polycor",
              # book gaps, batch D: several columns bell-shaped together (MVN::hz, mardia, royston)
              "MVN")
# S3d-3: the large optional packages of the Bayesian models (rstanarm with Stan). CI installs them in a step of their
# own; the needs_r fixture does not ask for them, so without rstanarm only its own tests skip (test_s3d3_bayesian.py)
R_PACKAGES_HEAVY = ("rstanarm", "rstan", "posterior")


@pytest.fixture
def needs_r():
    """For tests of methods that call R (simplydata[r]): skipped where R, rpy2 or the R
    packages are missing, except when SIMPLYDATA_REQUIRE_R=1 (CI), where they must run."""
    import os

    from simplydata._r import r_ready

    if not r_ready(R_PACKAGES):
        listed = ", ".join(R_PACKAGES)
        if os.environ.get("SIMPLYDATA_REQUIRE_R") == "1":
            pytest.fail(f"SIMPLYDATA_REQUIRE_R=1 but R, rpy2 or one of the R packages {listed} is missing")
        pytest.skip(f"needs R with {listed} (pip install 'simplydata[r]')")


def r_table(name, parse_dates=None):
    """A table of the reliability study that comes from a GPL or LGPL R package (validation/r_data.py: "mtcars.csv"
    or "mtcars"), read from the installed package; nothing is stored or downloaded. Skipped where R or the package
    is missing, except when SIMPLYDATA_REQUIRE_R=1 (CI), where that fails."""
    import importlib.util
    import os
    import pathlib
    import sys

    key = "simplydata_validation_r_data"
    if key not in sys.modules:
        path = pathlib.Path(__file__).resolve().parents[1] / "validation" / "r_data.py"
        spec = importlib.util.spec_from_file_location(key, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[key] = module
        spec.loader.exec_module(module)
    r_data = sys.modules[key]
    if not r_data.ready(name):
        packages = ", ".join(r_data.packages(name)) or "its datasets package"
        if os.environ.get("SIMPLYDATA_REQUIRE_R") == "1":
            pytest.fail(f"SIMPLYDATA_REQUIRE_R=1 but R or {packages} is missing (the {name} data come from R)")
        pytest.skip(f"the {name} data are read from R ({packages}); not installed here")
    table = r_data.read(name)
    for column in parse_dates or ():
        table[column] = pd.to_datetime(table[column])
    return table


@pytest.fixture
def needs_r_4_6(needs_r):
    """For R answers that R 4.6.0 changed (wilcox.test() exact with tied values): skipped on older R."""
    import numpy as np

    from simplydata._r import r_call

    if not bool(np.asarray(r_call('getRversion() >= "4.6.0"'))[0]):
        pytest.skip("needs R 4.6.0 or later (wilcox.test() exact with tied values)")


@pytest.fixture
def needs_plotly():
    """For tests of web pages (simplydata[web]): skipped where plotly is not installed, except when
    SIMPLYDATA_REQUIRE_PLOTLY=1 (CI), where they must run."""
    try:
        import plotly  # noqa: F401
    except ImportError:
        if os.environ.get("SIMPLYDATA_REQUIRE_PLOTLY") == "1":
            pytest.fail("SIMPLYDATA_REQUIRE_PLOTLY=1 but plotly is missing (pip install 'simplydata[web]')")
        pytest.skip("needs plotly (pip install 'simplydata[web]')")


@pytest.fixture
def needs_venn():
    """For tests of Venn diagrams (simplydata[venn], book gaps batch B): skipped where matplotlib-venn is not
    installed, except when SIMPLYDATA_REQUIRE_VENN=1 (CI), where they must run."""
    try:
        import matplotlib_venn  # noqa: F401
    except ImportError:
        if os.environ.get("SIMPLYDATA_REQUIRE_VENN") == "1":
            pytest.fail("SIMPLYDATA_REQUIRE_VENN=1 but matplotlib-venn is missing (pip install 'simplydata[venn]')")
        pytest.skip("needs matplotlib-venn (pip install 'simplydata[venn]')")


@pytest.fixture(autouse=True)
def no_browser(tmp_path, monkeypatch):
    """chart.show_in_web_page() never opens a browser in the tests: the opener only records the address, and the
    page is written to the test's own temporary folder (simplydata._web)."""
    import webbrowser

    from simplydata import _web

    opened = []
    monkeypatch.setattr(webbrowser, "open", lambda address, *args, **kwargs: opened.append(address) or True)
    monkeypatch.setitem(_web.WEB_PAGE_FOLDER, "folder", str(tmp_path))
    yield opened


@pytest.fixture
def needs_sympy():
    """For tests of exact maths (simplydata[exact]): skipped where SymPy is not installed, except when
    SIMPLYDATA_REQUIRE_SYMPY=1 (CI), where they must run."""
    try:
        import sympy  # noqa: F401
    except ImportError:
        if os.environ.get("SIMPLYDATA_REQUIRE_SYMPY") == "1":
            pytest.fail("SIMPLYDATA_REQUIRE_SYMPY=1 but SymPy is missing (pip install 'simplydata[exact]')")
        pytest.skip("needs SymPy (pip install 'simplydata[exact]')")


@pytest.fixture
def needs_control():
    """For tests of the measures that come from python-control (simplydata[systems]): skipped where it is
    not installed, except when SIMPLYDATA_REQUIRE_CONTROL=1 (CI), where they must run."""
    import os

    try:
        import control  # noqa: F401
    except ImportError:
        if os.environ.get("SIMPLYDATA_REQUIRE_CONTROL") == "1":
            pytest.fail("SIMPLYDATA_REQUIRE_CONTROL=1 but python-control is missing (pip install 'simplydata[systems]')")
        pytest.skip("needs python-control (pip install 'simplydata[systems]')")


# The places that are meant to run R (each calls simplydata._r.r_call). Reaching R from anywhere
# else is a mistake: a word that should work without R.
R_ENTRY_POINTS = {
    ("power.py", "_pwr"),
    ("table/patterns.py", "_r_kmeans"), ("table/patterns.py", "_r_nmds"), ("table/patterns.py", "_r_permanova"),
    ("table/survival.py", "cox_zph"), ("table/between.py", "__init__"), ("table/models.py", "_explain_imputed"),
    ("table/post_hoc.py", "pair_letters"), ("table/summaries.py", "_summary_interval"),
    ("power.py", "find_how_many_needed"), ("power.py", "_interval_width_needed"), ("power.py", "call"),
    ("table/accuracy_words.py", "roc_engine"), ("table/accuracy_words.py", "compare_accuracy"),
    ("table/risk_words.py", "_prop_test_one_sided"), ("table/agreement_words.py", "_icc"),
    ("table/agreement_words.py", "_krippendorff"), ("table/agreement_words.py", "_ccc"),
    ("table/agreement_words.py", "find_limits_of_agreement"), ("table/agreement_words.py", "find_reliability_of"),
    ("words/agreement_charts.py", "_roc_points"), ("words/agreement_charts.py", "draw_trade_off_curve"),
    ("words/agreement_charts.py", "_draw_difference_dots"), ("words/agreement_charts.py", "draw_difference_dots"),
    ("table/stat_tests.py", "_z_test"), ("table/stat_tests.py", "_trend_test"), ("table/stat_tests.py", "_counts_engine"),
    ("table/summaries.py", "_ordinal_association"), ("table/summaries.py", "_partial_correlation"),
    ("table/correlation_words.py", "compare_correlations"), ("table/rows.py", "_test_outliers"),
    ("table/models.py", "_glmer"), ("table/models_more.py", "fit_shares"), ("table/models_more.py", "fit_zeros"),
    ("table/anova_tables.py", "eta_squared"), ("table/anova_tables.py", "anova_glm"),
    ("table/anova_tables.py", "need_r_for"),
    ("table/models_r.py", "emmeans_table"), ("table/models_r.py", "lmer_r"), ("table/models_r.py", "geeglm_r"),
    ("table/models_r.py", "repeated_anova"), ("table/models_r.py", "group_influence"), ("table/models_r.py", "robust_cov"),
    ("table/models_r.py", "vif_r"), ("table/models_r.py", "gam_r"), ("table/models_r.py", "nakagawa_r"),
    ("table/models_r.py", "profile_intervals"),
    # book gaps, batch B: the loglinear analysis (MASS), within-subject error bars (Rmisc), AR(1) inside a mixed model
    # (nlme) and r from a reported statistic (effectsize)
    ("table/loglinear.py", "loglinear"), ("words/stats.py", "within_errors"), ("table/checking_r.py", "lme_ar1"),
    ("_sdata_tests.py", "find_correlation_from"),
    # book gaps, batch C: the rest of the trimmed-average family (WRS2), hidden bell curves (polycor), Hartley's Fmax
    # (PMCMRplus)
    ("table/trimmed_more.py", "factorial"), ("table/trimmed_more.py", "_rmanova"), ("table/trimmed_more.py", "_bwtrim"),
    ("table/trimmed_more.py", "matched_pairs"), ("table/trimmed_more.py", "ancova"),
    ("table/trimmed_more.py", "bootstrap_groups"), ("table/hidden_bell.py", "hidden_bell_curves"),
    ("table/stat_tests.py", "_hartley"),
    # book gaps, batch D: several columns bell-shaped together (MVN) and stepwise selection by AIC (stats::step)
    ("table/joint_shape.py", "joint_shape"), ("table/checking_r.py", "stepwise"),
    # book gaps, batch A: trimmed averages (WRS2) and the influence measures of a GLM
    ("table/trimmed.py", "several_groups"), ("table/trimmed.py", "pairs"), ("table/trimmed.py", "before_and_after"),
    ("table/models_r.py", "influence_measures"), ("table/summaries.py", "_semi_partial_correlation"),
    ("table/time_series.py", "check_steady_over_time"), ("_signals.py", "_lomb_scargle"),
    ("_trend_season.py", "_r_stl_periodic"), ("_trend_season.py", "_r_mann_kendall"),
    ("_forecast.py", "r_forecast"), ("_forecast.py", "r_change_points"), ("_smoothing.py", "smooth"),
    # S3a-2 (lines and curves)
    ("table/lines_r.py", "dose_response"), ("table/lines_r.py", "dose_response_curve"), ("table/lines_r.py", "bends"),
    ("table/lines_r.py", "two_error_line"), ("table/lines_r.py", "loess"), ("table/lines_r.py", "percentile_lines"),
    ("table/lines_r.py", "self_start"), ("table/lines_r.py", "power_transform"),
    # S3a-3 (checking and comparing)
    ("table/checking_r.py", "gls"), ("table/checking_r.py", "lasso"), ("table/checking_r.py", "left_out_rows"),
    ("table/checking_r.py", "hosmer"), ("table/checking_r.py", "model_contrasts"),
    ("table/checking_r.py", "group_levels"), ("table/checking_r.py", "nested_anova"),
    # S3b-3 (survival and person-time)
    ("table/survival_r.py", "risk_curves"), ("table/survival_r.py", "grays_test"), ("table/survival_r.py", "fine_gray"),
    ("table/survival_r.py", "survival_regression"), ("table/survival_r.py", "restricted_means"),
    ("table/survival_r.py", "rmst_difference"), ("table/survival_r.py", "life_table"),
    ("table/survival_r.py", "adjusted_curves"), ("table/survival_r.py", "cox_start_stop"),
    ("words/survival.py", "draw_risk_curves"),
    # S3b-1 (combining studies)
    ("table/meta_r.py", "combine"),
    # S3b-2 (planning a study)
    ("power_r.py", "_r"),
    # S3c-1 (communities and resistomes)
    ("table/community_r.py", "_need"),
    ("table/community_r.py", "_call"),
    ("table/community_r.py", "r_distances"),
    ("table/community_r.py", "diversity"),
    ("table/community_r.py", "richness_curves"),
    ("table/community_r.py", "log_ratios"),
    ("table/community_r.py", "principal_coordinates"),
    ("table/community_r.py", "constrained"),
    ("table/community_r.py", "anosim"),
    ("table/community_r.py", "simper"),
    ("table/community_r.py", "profile_correlation"),
    ("table/community_r.py", "silhouettes"),
    ("table/community_r.py", "discriminant"),
    ("table/community_r.py", "correspondence"),
    ("table/community_r.py", "multiple_correspondence"),
    ("words/community_charts.py", "draw_richness_curves"), ("words/community_charts.py", "_draw_richness"),
    # S3c-2 (hidden factors)
    ("table/factor_r.py", "explore"), ("table/factor_r.py", "confirm"),
    # S3c-3 (directions, places and extremes)
    ("table/places_r.py", "_need"), ("table/places_r.py", "_call"),
    ("words/place_charts.py", "draw_variogram"), ("words/place_charts.py", "draw_threshold_check"),
    ("words/place_charts.py", "_draw_variogram"), ("words/place_charts.py", "_draw_threshold_check"),
    # S3d-2 (epidemiology and cause and effect)
    ("table/causal_r.py", "balance"), ("table/epi_r.py", "attributable"), ("table/epi_r.py", "direct"),
    ("table/epi_r.py", "indirect"), ("table/imputation_more.py", "fill_in"),
    ("table/imputation_more.py", "correlation_imputed"), ("table/imputation_more.py", "survival_imputed"),
    # S3d-1 (planning and surveys)
    ("designs.py", "make_random_assignments"), ("designs.py", "make_design_table"), ("designs.py", "_r_version"),
    ("table/survey_r.py", "_call"),
    # S3d-3 (Bayesian methods)
    ("table/bayes_r.py", "_light_call"), ("table/bayes_r.py", "need_heavy"), ("table/bayes_r.py", "stan_model"),
    ("table/bayes_r.py", "predictive_check"),
    # reference-test fixes A9 and A13: R's exact p-values (each falls back to the approximation without R)
    ("table/stat_tests.py", "_mann_whitney"), ("table/summaries.py", "_spearman_p_from_r"),
    # tied values: R 4.6's exact signed-rank p-value and R ansari.test() (each falls back to SciPy without R)
    ("table/stat_tests.py", "_signed_rank"), ("table/stat_tests.py", "_ansari"),
}


def _through_r_entry_point(tb) -> bool:
    import traceback

    for frame in traceback.extract_tb(tb):
        path = frame.filename.replace("\\", "/")
        if any(path.endswith("simplydata/" + file) and frame.name == name for file, name in R_ENTRY_POINTS):
            return True
    return False


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    """A test stopped by "R is not ready" (RMissing):
    - SIMPLYDATA_REQUIRE_R=1 (CI with R): fails, the R tests must run;
    - SIMPLYDATA_NO_R=1 (CI without R): skipped only when R was reached through one of
      R_ENTRY_POINTS (or the test asks for needs_r); otherwise it fails, so a word that should
      not need R is caught;
    - otherwise (a computer without R): skipped."""
    import os

    outcome = yield
    error = outcome.excinfo
    if error is None or os.environ.get("SIMPLYDATA_REQUIRE_R") == "1":
        return
    from simplydata._r import RMissing

    if not isinstance(error[1], RMissing):
        return
    if os.environ.get("SIMPLYDATA_NO_R") == "1" and not _through_r_entry_point(error[2]):
        return  # keep the failure: this code was not meant to need R
    outcome.force_exception(pytest.skip.Exception("needs R (pip install 'simplydata[r]' and R)"))
