"""Understanding 103 Packages, chapter 9: simplydata and statsmodels (with patsy)
Program 5 of 6: Time series: trend, season and forecasts

What statsmodels is for: statsmodels fits statistical models: it explains one column by others and says how
sure it is. It also has survival curves, risks and rates, time series and sample sizes. patsy, which comes
with statsmodels, turns a short formula into the columns a model needs.

What this program does: It splits a series into trend and season, finds how much it is like itself months
back, and forecasts the next year.

Read it from the first line to the last. Each step says in plain words what it does and which statsmodels job
it is. You do not need to know statsmodels to read it. Run it with: python
programs/statsmodels/05_time_series_trend_season.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table visitors: the visitors of two made-up museums in each month for 12 years.
# statsmodels job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("visitors")
table.show_first_rows(3)

# ---- Step 2: Split into trend and season
# The visitors of each museum are split into a slow trend, a season that repeats every year, and the rest.
# statsmodels job: a seasonal and trend split by loess (STL).
table.add_trend_and_season("visitors", sorted_by="month", repeats_every="year", for_each_group_in="museum")
table.show_first_rows(3)

# ---- Step 3: How much a column is like itself months back
# A pattern that repeats every year shows as a high correlation 12 months back. The answer is a table with one
# row for each number of months; this shows the row for 12.
# statsmodels job: the autocorrelation (acf).
alike = table.find_autocorrelation_of("visitors", sorted_by="month", rows_back=24, for_each_group_in="museum")
alike.keep_rows_where("rows back", is_equal_to=12)
alike.keep_columns("museum", "rows back", "correlation")
alike.show()

# ---- Step 4: Forecast two museums together
# First each museum gets a column of its own visitors, one row for each month. Then the two are forecast
# together for the next 12 months: each forecast uses the last 12 months of both.
# statsmodels job: a vector autoregression (VAR).
museums = table.make_copy()
museums.keep_columns("month", "museum", "visitors")
museums.spread_into_columns(names_from="museum", values_from="visitors")
together = museums.forecast(["Harbour Museum", "Hill Gallery"], sorted_by="month", rows_back=12, steps_ahead=12)
together.show_first_rows(3)

# ---- Step 5: Does one museum help to forecast the other
# Two museums with the same busy months seem to predict each other. So each number first becomes the change
# from the same month a year before, which takes out the season and the steady growth. Then the test asks
# whether the past of one museum still helps to forecast the other, beyond its own past.
# statsmodels job: the Granger causality test (grangercausalitytests).
changes = table.make_copy()
changes.add_change_column("change", from_column="visitors", rows_back=12, for_each_group_in="museum")
changes.keep_columns("month", "museum", "change")
changes.spread_into_columns(names_from="museum", values_from="change")
changes.remove_rows_with_empty_cells_in("Harbour Museum")
changes.forecast(["Harbour Museum", "Hill Gallery"], sorted_by="month", rows_back=12, show="what helps predict")

# ---- Step 6: The same for a list of numbers
# This keeps one museum and takes its visitors as a list of numbers, in month order.
# statsmodels job: the autocorrelation (acf).
table.keep_rows_where("museum", is_equal_to="Harbour Museum")
harbour = table.get_column("visitors")
harbour.find_autocorrelation(rows_back=12)


# ---- What you learned
# You can split a column into trend, season and the rest, find the autocorrelation of a column or a list, and
# forecast the next values with an interval.
