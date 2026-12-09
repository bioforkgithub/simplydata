"""The reliability study for statsmodels batch 3 (approved by Manish 2026-12-03): time-series models. Each case runs
the word on real data and compares it with its parent called directly: R forecast for the one-column forecast jobs
(owner's judgement J6), statsmodels for the rest, and with R where R has the same method (urca, lmtest, lm()).

cases.py loads this file and calls add_to(), which adds the cases below to its own CASES. The datasets (AirPassengers
and Seatbelts) are already in the study.
"""

from __future__ import annotations


def _cases(Case):
    return [
        # 3.1 automatic ETS (R forecast::ets, J6)
        Case("table.forecast", "trend=\"automatic\", season=\"automatic\": the next 12 months of airline passengers, "
                               "1949-1960, with the form of exponential smoothing chosen by ets",
             "AirPassengers", "real data", option='trend="automatic", season="automatic"',
             ours="""
                 r = sdata.table(data).forecast("passengers", repeats_every=12, trend="automatic",
                                                season="automatic").as_pandas()
                 {"forecast 1": r["forecast"][0], "forecast 12": r["forecast"][11],
                  "low 12": r["forecast 95 % prediction low"][11], "high 12": r["forecast 95 % prediction high"][11]}
             """,
             r="""
                 f <- forecast::forecast(forecast::ets(ts(passengers, frequency = 12), model = "ZZZ"), h = 12,
                                         level = 95)
                 list(`forecast 1` = f$mean[1], `forecast 12` = f$mean[12], `low 12` = f$lower[12],
                      `high 12` = f$upper[12])
             """, r_packages=("forecast",), r_tolerance=1e-9, ours_r=("forecast",),
             note="R forecast::ets is the parent (owner's judgement J6): only it chooses the form automatically; "
                  "statsmodels ETSModel fits a form that is given."),
        # 3.2 STL then forecast (R forecast::stlf, J6)
        Case("table.forecast", "test_method=\"season removed first\": the next 12 months of airline passengers, the "
                               "season taken out by STL first",
             "AirPassengers", "real data", option='test_method="season removed first"',
             ours="""
                 r = sdata.table(data).forecast("passengers", repeats_every=12,
                                                test_method="season removed first").as_pandas()
                 {"forecast 1": r["forecast"][0], "forecast 12": r["forecast"][11],
                  "low 12": r["forecast 95 % prediction low"][11]}
             """,
             r="""
                 f <- forecast::stlf(ts(passengers, frequency = 12), h = 12, level = 95, s.window = 7)
                 list(`forecast 1` = f$mean[1], `forecast 12` = f$mean[12], `low 12` = f$lower[12])
             """, r_packages=("forecast",), r_tolerance=1e-9, ours_r=("forecast",),
             note="s.window = 7 is add_trend_and_season's season_window= default (R stlf's own default is 13)."),
        # 3.3 ARIMA with outside columns (R forecast::Arima(xreg =), J6)
        Case("table.forecast", "using=: drivers killed or seriously injured in the last 12 months of 1984, forecast "
                               "with the front-seat casualties as an outside column",
             "Seatbelts", "real data", option="using=",
             ours="""
                 r = sdata.table(data).forecast("drivers", sorted_by="month", repeats_every=12, test_method="arima",
                                                order=(1, 0, 0), seasonal_order=(0, 1, 1), using=["front"],
                                                check_on_last=12).as_pandas()
                 {"forecast 1": r["forecast"][0], "forecast 12": r["forecast"][11],
                  "high 12": r["forecast 95 % prediction high"][11]}
             """,
             r="""
                 n <- length(drivers); X <- matrix(front, ncol = 1); colnames(X) <- "front"
                 m <- forecast::Arima(ts(drivers[1:(n - 12)], frequency = 12), order = c(1, 0, 0),
                                      seasonal = list(order = c(0, 1, 1), period = 12),
                                      xreg = X[1:(n - 12), , drop = FALSE], method = "ML")
                 f <- forecast::forecast(m, xreg = X[(n - 11):n, , drop = FALSE], level = 95)
                 list(`forecast 1` = f$mean[1], `forecast 12` = f$mean[12], `high 12` = f$upper[12])
             """, r_packages=("forecast",), r_tolerance=1e-8, ours_r=("forecast",),
             note="R forecast::Arima is the parent (J6). statsmodels SARIMAX(exog=) fits the same model with its own "
                  "state-space likelihood and starting values, so its estimates agree only to about 1e-3."),
        # 3.4 VAR and the Granger tests
        Case("table.forecast", "a list with rows_back=2: front- and rear-seat casualties forecast together for 12 "
                               "months (a vector autoregression)",
             "Seatbelts", "real data", option="a list of columns",
             ours="""
                 r = sdata.table(data).forecast(["front", "rear"], sorted_by="month", rows_back=2).as_pandas()
                 {"front 1": r["forecast"][0], "front 12": r["forecast"][11], "rear 1": r["forecast"][12],
                  "rear 12 high": r["forecast 95 % prediction high"][23]}
             """,
             parent="""
                 from statsmodels.tsa.api import VAR
                 fit = VAR(data[["front", "rear"]].astype(float).reset_index(drop=True)).fit(2)
                 mean, low, high = fit.forecast_interval(fit.endog[-2:], 12, alpha=0.05)
                 {"front 1": mean[0, 0], "front 12": mean[11, 0], "rear 1": mean[0, 1], "rear 12 high": high[11, 1]}
             """, parent_label="statsmodels VAR",
             note="simplydata does not use R vars; statsmodels is the parent."),
        Case("table.forecast", "show=\"what helps predict\": do front-seat casualties help predict rear-seat "
                               "casualties, and the other way round (Granger tests, 2 months back)",
             "Seatbelts", "real data", option='show="what helps predict"',
             ours="""
                 r = sdata.table(data).forecast(["front", "rear"], sorted_by="month", rows_back=2,
                                                show="what helps predict").as_pandas()
                 {"F (rear helps front)": r["statistic"][0], "p (rear helps front)": r["p-value"][0],
                  "F (front helps rear)": r["statistic"][1], "p (front helps rear)": r["p-value"][1]}
             """,
             parent="""
                 from statsmodels.tsa.stattools import grangercausalitytests
                 a = grangercausalitytests(data[["front", "rear"]].astype(float), maxlag=[2])[2][0]["ssr_ftest"]
                 b = grangercausalitytests(data[["rear", "front"]].astype(float), maxlag=[2])[2][0]["ssr_ftest"]
                 {"F (rear helps front)": a[0], "p (rear helps front)": a[1], "F (front helps rear)": b[0],
                  "p (front helps rear)": b[1]}
             """, parent_label="statsmodels grangercausalitytests",
             r="""
                 a <- lmtest::grangertest(front ~ rear, order = 2); b <- lmtest::grangertest(rear ~ front, order = 2)
                 list(`F (rear helps front)` = a$F[2], `p (rear helps front)` = a$`Pr(>F)`[2],
                      `F (front helps rear)` = b$F[2], `p (front helps rear)` = b$`Pr(>F)`[2])
             """, r_packages=("lmtest",), r_tolerance=1e-9),
        # 3.5 unit roots with a break, range and Leybourne
        Case("table.check_steady_over_time", "test_method=\"one break\": do the drivers killed or seriously injured "
                                             "stay steady around one level if one jump is allowed?",
             "Seatbelts", "real data", option='test_method="one break"',
             ours="""
                 r = sdata.table(data).check_steady_over_time("drivers", sorted_by="month",
                                                              test_method="one break").as_pandas()
                 {"statistic": r["statistic"][0], "p-value": r["p-value"][0], "rows back": r["rows back"][0]}
             """,
             parent="""
                 from statsmodels.tsa.stattools import zivot_andrews
                 s, p, _, lags, _ = zivot_andrews(data["drivers"].to_numpy(float), regression="c")
                 {"statistic": s, "p-value": p, "rows back": float(lags)}
             """, parent_label="statsmodels zivot_andrews",
             r="""
                 z <- urca::ur.za(drivers, model = "intercept", lag = 13)
                 n <- length(drivers); k <- floor(0.15 * n)
                 list(statistic = unname(z@teststat),
                      `statistic (statsmodels' rules)` = min(z@tstats[(k + 1):(n - k - 1)], na.rm = TRUE))
             """, r_packages=("urca",), r_tolerance=1e-9,
             r_explained=(" (statsmodels' rules)",
                          "statsmodels zivot_andrews searches for the break only in the middle 70 % of the readings "
                          "(trim=0.15, as Zivot and Andrews 1992), R urca::ur.za at every reading; here R's smallest "
                          "t-statistic lies at month 168, outside that middle part. Over the same middle part R's "
                          "t-statistics give statsmodels' number. simplydata gives statsmodels' number, its parent's."),
             note="R urca::ur.za takes the rows back as given (lag = 13, the number statsmodels chose by AIC). Its "
                  "p-value is not reported by urca."),
        Case("table.check_steady_over_time", "test_method=\"range\" and \"leybourne\": the range unit-root and "
                                             "Leybourne-McCabe tests of the drivers killed or seriously injured",
             "Seatbelts", "real data", option='test_method="range", "leybourne"',
             ours="""
                 t = sdata.table(data)
                 a = t.check_steady_over_time("drivers", sorted_by="month", test_method="range").as_pandas()
                 b = t.check_steady_over_time("drivers", sorted_by="month", test_method="leybourne").as_pandas()
                 {"range statistic": a["statistic"][0], "range p-value": a["p-value"][0],
                  "Leybourne statistic": b["statistic"][0], "Leybourne p-value": b["p-value"][0]}
             """,
             parent="""
                 from statsmodels.tsa.stattools import leybourne, range_unit_root_test
                 x = data["drivers"].to_numpy(float)
                 a = range_unit_root_test(x, result_object=False)
                 b = leybourne(x, regression="c")
                 {"range statistic": a[0], "range p-value": a[1], "Leybourne statistic": b[0],
                  "Leybourne p-value": b[1]}
             """, parent_label="statsmodels range_unit_root_test and leybourne",
             note="Neither test is in an R package simplydata uses; statsmodels is the parent."),
        # 3.6 ARDL and the error-correction form
        Case("table.explain", "sorted_by= with rows_back=2: drivers killed or seriously injured from their last 2 "
                              "months and the front-seat casualties now and in the last 2 months",
             "Seatbelts", "real data", option="sorted_by=, rows_back=",
             ours="""
                 r = sdata.table(data).explain("drivers", using=["front"], sorted_by="month",
                                               rows_back=2).as_pandas().set_index("term")
                 {"drivers.L1": r.loc["drivers.L1", "estimate"], "front.L0": r.loc["front.L0", "estimate"],
                  "front.L2 standard error": r.loc["front.L2", "standard error"]}
             """,
             parent="""
                 from statsmodels.tsa.api import ARDL
                 fit = ARDL(data["drivers"].astype(float).reset_index(drop=True), 2,
                            data[["front"]].astype(float).reset_index(drop=True), 2).fit()
                 {"drivers.L1": fit.params["drivers.L1"], "front.L0": fit.params["front.L0"],
                  "front.L2 standard error": fit.bse["front.L2"]}
             """, parent_label="statsmodels ARDL",
             r="""
                 n <- length(drivers); i <- 3:n
                 m <- lm(drivers[i] ~ drivers[i - 1] + drivers[i - 2] + front[i] + front[i - 1] + front[i - 2])
                 list(drivers.L1 = unname(coef(m)[2]), front.L0 = unname(coef(m)[4]),
                      `front.L2 standard error` = unname(sqrt(diag(vcov(m)))[6]))
             """, r_tolerance=1e-9,
             note="R has no ARDL package simplydata uses; lm() on the lagged columns is the same least-squares fit."),
        Case("table.explain", "show=\"long run\": the long-run link between drivers killed or seriously injured and "
                              "front-seat casualties, and the bounds test",
             "Seatbelts", "real data", option='show="long run"',
             ours="""
                 r = sdata.table(data).explain("drivers", using=["front"], sorted_by="month", rows_back=2,
                                               show="long run").as_pandas()
                 {"front (long-run relation)": r["estimate"][2], "bounds F": r["statistic"][3],
                  "bounds p (wanders)": r["p-value"][4]}
             """,
             parent="""
                 from statsmodels.tsa.api import ARDL, UECM
                 fit = UECM.from_ardl(ARDL(data["drivers"].astype(float).reset_index(drop=True), 2,
                                           data[["front"]].astype(float).reset_index(drop=True), 2)).fit()
                 b = fit.bounds_test(case=3)
                 {"front (long-run relation)": fit.ci_params["front"], "bounds F": b.statistic,
                  "bounds p (wanders)": b.pvalue["upper"]}
             """, parent_label="statsmodels UECM and bounds_test"),
        # 3.7 rolling and recursive slopes
        Case("table.add_rolling_column", "show=\"slope\": the slope of drivers killed or seriously injured on "
                                         "front-seat casualties in each window of 24 months",
             "Seatbelts", "real data", option='show="slope"',
             ours="""
                 r = sdata.table(data).add_rolling_column("slope", from_column="drivers", with_column="front",
                                                          window=24, show="slope").as_pandas()
                 {"slope 24": r["slope"][23], "slope 100": r["slope"][99], "slope 192": r["slope"][191]}
             """,
             parent="""
                 import statsmodels.api as sm
                 from statsmodels.regression.rolling import RollingOLS
                 p = RollingOLS(data["drivers"].to_numpy(float), sm.add_constant(data["front"].to_numpy(float)),
                                window=24).fit().params[:, 1]
                 {"slope 24": p[23], "slope 100": p[99], "slope 192": p[191]}
             """, parent_label="statsmodels RollingOLS",
             r="""
                 s <- function(i) unname(coef(lm(drivers[(i - 23):i] ~ front[(i - 23):i]))[2])
                 list(`slope 24` = s(24), `slope 100` = s(100), `slope 192` = s(192))
             """, r_tolerance=1e-9),
        Case("table.add_running_column", "show=\"slope\": the slope of drivers on front-seat casualties over all "
                                         "the months so far",
             "Seatbelts", "real data", option='show="slope"',
             ours="""
                 r = sdata.table(data).add_running_column("slope", from_column="drivers", with_column="front",
                                                          show="slope").as_pandas()
                 {"slope 12": r["slope"][11], "slope 192": r["slope"][191]}
             """,
             parent="""
                 import statsmodels.api as sm
                 fit = sm.RecursiveLS(data["drivers"].to_numpy(float),
                                      sm.add_constant(data["front"].to_numpy(float))).fit()
                 p = fit.recursive_coefficients.filtered[1]
                 {"slope 12": p[11], "slope 192": p[191]}
             """, parent_label="statsmodels RecursiveLS", parent_tolerance=1e-8,
             r="""
                 s <- function(i) unname(coef(lm(drivers[1:i] ~ front[1:i]))[2])
                 list(`slope 12` = s(12), `slope 192` = s(192))
             """, r_tolerance=1e-8,
             note="Recursive least squares gives, at each row, the least-squares slope of the rows so far."),
    ]


def add_to(namespace) -> None:
    """Add the statsmodels batch 3 cases to cases.py."""
    namespace["CASES"].extend(_cases(namespace["Case"]))
