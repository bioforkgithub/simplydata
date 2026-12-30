"""Understanding 103 Packages, chapter 21: simplydata and R: Time series and signals
Program 2 of 2: Forecasts

What these R packages are for: These R packages look at readings in time order: is there a trend, is the
series steady, where does it change, what comes next, and which cycles are in readings taken at uneven times.

What this program does: It forecasts monthly visitors in several ways, draws and compares the forecasts, and
uses a second column to help.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_time_series/02_forecasts.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table visitors: made-up monthly visitors to two museums over 12 years.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("visitors")
table.show_first_rows(3)

# ---- Step 2: Forecast each museum
# order="automatic" lets R choose the ARIMA model for each museum, with a season of 12 months.
# R (forecast) job: automatic ARIMA forecasts (auto.arima, forecast).
table.forecast("visitors", sorted_by="month", test_method="arima", order="automatic", repeats_every=12,
               for_each_group_in="museum")

# ---- Step 3: Exponential smoothing chosen by the data
# This keeps one museum. trend= and season= let R choose whether the forecast has a trend and a season. The
# answer says that the leftover errors still hold a pattern, so another method may do better; step 6 compares
# some.
# R (forecast) job: automatic exponential smoothing (ets).
table.keep_rows_where("museum", is_equal_to="Harbour Museum")
table.forecast("visitors", sorted_by="month", repeats_every="year", trend="automatic", season="automatic",
               steps_ahead=6)

# ---- Step 4: Take the season out first
# This takes out the season, forecasts what is left, and puts the season back.
# R (forecast) job: forecasts after a seasonal split (stlf).
table.forecast("visitors", sorted_by="month", repeats_every="year", test_method="season removed first",
               steps_ahead=6)

# ---- Step 5: Draw a forecast
# The line is the past. After it come the next 12 months, with their intervals as the shaded part.
# R (forecast) job: the forecast, for the chart (forecast).
chart = sdata.chart(table).draw_lines(x="month", y="visitors")
chart.draw_forecast(steps_ahead=12, repeats_every="year")
chart.save("visitors_forecast.png")

# ---- Step 6: Which forecast was best
# Each method forecasts the last months from the months before them, and the errors are compared.
# R (forecast) job: comparing forecast accuracy (accuracy).
table.compare_forecasts_for("visitors", sorted_by="month", repeats_every="year")

# ---- Step 7: Forecast a list of numbers
# A list of monthly numbers can be forecast too, here the next 12 months.
# R (forecast) job: forecasting a series (forecast).
numbers = table.get_column("visitors")
numbers.forecast(steps_ahead=12, repeats_every=12)

# ---- Step 8: A forecast with a second column
# A second, made-up practice table has a machine signal and its vibration. using= gives the vibration to the
# model, and the second forecast leaves it out; both are checked on the last 12 readings. The average error
# (MAE) is 0.493 with the vibration and 0.466 without it, so here it does not make the forecast better.
# R (forecast) job: ARIMA with extra columns (Arima with xreg).
sensor = sdata.get_example("sensor")
sensor.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), using=["vibration"],
                check_on_last=12)
sensor.forecast("signal", sorted_by="time", test_method="arima", order=(1, 0, 0), check_on_last=12)

# ---- Step 9: Cycles in readings at uneven times
# This keeps a random half of the readings, so the times between them are uneven. The Lomb-Scargle method
# still finds the strongest cycles, near 5, 20 and 50 a second.
# R (lomb) job: the Lomb-Scargle periodogram (lsp).
sensor.keep_random_rows(500, with_seed=1)
sensor.find_spectrum_of("signal", sorted_by="time", test_method="lomb-scargle")


# ---- What you learned
# You can forecast with ARIMA and exponential smoothing chosen by the data, take the season out first, draw
# and compare forecasts, forecast a list, use another column, and find cycles in uneven readings.
