"""Understanding 103 Packages, chapter 20: simplydata and R: Places, directions and extremes
Program 1 of 2: The 100-year sea level

What these R packages are for: These R packages answer questions about where and how extreme: is there a
preferred direction, are nearby places alike, how far apart are places still alike, and how high is the
100-year sea level.

What this program does: It finds the 100-year sea level, fits the extreme value distributions, and chooses a
threshold for heavy rain.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_places_extremes/01_100_year_sea_level.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table sea_levels: the made-up highest sea level of each year at one place, in
# metres.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("sea_levels")
table.show_first_rows(3)

# ---- Step 2: The 100-year sea level
# The highest sea level of each year is used to find the level reached on average once in 100 years.
# R (extRemes) job: return levels from the generalised extreme value distribution (fevd, return.level).
table.find_return_levels_of("sea_level", once_in=[100], sorted_by="year")

# ---- Step 3: Fit the extreme value distribution
# This fits the GEV distribution to the yearly highest levels and gives its three numbers.
# R (extRemes) job: fitting the GEV distribution (fevd).
table.fit_distribution_to("sea_level", distribution="gev").turn_into_table()

# ---- Step 4: Choose a threshold for heavy rain
# A second practice table has the made-up daily rain of ten years. The chart helps to choose the level above
# which rain counts as extreme. From a good level on, the upper line is about straight and the shapes below
# stay about the same.
# R (extRemes) job: threshold choice plots (threshrange.plot).
rain = sdata.get_example("rain")
chart = sdata.chart(rain)
chart.draw_threshold_check(x="rain", between=[10, 30])
chart.save("rain_threshold.png")

# ---- Step 5: Fit the rain above the threshold
# This keeps the days with more than 20 mm and fits the generalised Pareto distribution to the rain above 20
# mm.
# R (extRemes) job: fitting the generalised Pareto distribution (fevd with type="GP").
rain.keep_rows_where("rain > 20")
rain.add_column("excess", "rain - 20")
rain.fit_distribution_to("excess", distribution="generalised pareto").turn_into_table()


# ---- What you learned
# You can find return levels, fit the GEV and generalised Pareto distributions, and choose a threshold for
# extremes.
