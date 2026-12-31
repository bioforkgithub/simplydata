"""Understanding 103 Packages, chapter 5: simplydata and matplotlib
Program 8 of 13: Lines, shading and error bars

What matplotlib is for: matplotlib draws charts. It gives every chart its canvas, its axes, its titles and its
legend, and it draws the special charts: pie, polar, contour, 3D, arrows and shapes. You can save the chart as
a picture or a PDF.

What this program does: It adds lines and shaded bands to a chart, draws error bars, a line with a slope, a
smooth line and small histograms at the edges, and draws answers on a scale.

Read it from the first line to the last. Each step says in plain words what it does and which matplotlib job
it is. You do not need to know matplotlib to read it. Run it with: python
programs/matplotlib/08_lines_shading_error_bars.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table growth: the population and the share of forest in four made-up countries over
# 25 years.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("growth")
table.show_first_rows(3)

# ---- Step 2: Draw an upright line at one year
# This draws the population of each country over the years. draw_line_at_x() adds a dashed line at the year
# 2010, with the year written on it.
# matplotlib job: drawing a vertical line.
chart = sdata.chart(table)
chart.draw_lines(x="year", y="population", colour="country")
chart.draw_line_at_x(2010, labelled="2010")
chart.save("line_x.png")

# ---- Step 3: Draw a flat line at one value
# draw_line_at_y() adds a line across the chart at a population of 20.
# matplotlib job: drawing a horizontal line.
chart.draw_line_at_y(20, labelled="20")
chart.save("line_y.png")

# ---- Step 4: Shade a stretch of years
# shade_between_x() shades the years 2008 to 2012 behind the lines.
# matplotlib job: shading a vertical band.
chart.shade_between_x(2008, 2012)
chart.save("shade_x.png")

# ---- Step 5: Shade a band of values
# shade_between_y() shades the populations from 10 to 20 behind the lines.
# matplotlib job: shading a horizontal band.
chart.shade_between_y(10, 20)
chart.save("shade_y.png")

# ---- Step 6: Shade where something is true
# shade_where() shades every year in which a country has a population above 46. The condition is written as in
# keep_rows_where.
# matplotlib job: shading where a condition holds.
chart.shade_where("population > 46")
chart.save("shade_where.png")

# ---- Step 7: Draw error bars
# This draws a dot for each country and year. draw_error_bars() adds the average of each year as a short black
# line, and a bar one standard error up and down from it. The bars are long because an average of only four
# countries, which differ a lot, is not sure.
# matplotlib job: drawing error bars.
mean = sdata.chart(table)
mean.draw_dots(x="year", y="population")
mean.draw_error_bars("standard error")
mean.save("error_bars.png")

# ---- Step 8: Draw a line with a slope
# This draws forest against population, a dot for each country and year. draw_line_with_slope(1) adds the line
# where both numbers are the same.
# matplotlib job: drawing a straight line with a given slope.
dots = sdata.chart(table)
dots.draw_dots(x="population", y="forest", colour="country")
dots.draw_line_with_slope(1, labelled="same number")
dots.save("slope.png")

# ---- Step 9: Draw a smooth line through the dots
# draw_smooth_line() draws a curve that follows the dots of each country, so a trend shows even when it is not
# straight.
# statsmodels job: drawing a smoothed line (LOWESS).
dots.draw_smooth_line()
dots.save("smooth.png")

# ---- Step 10: Add small histograms at the edges
# draw_side_histograms() adds a small histogram along the top and the right edge, so you also see how each
# column spreads.
# matplotlib job: adding marginal histograms.
dots.draw_side_histograms()
dots.save("side.png")

# ---- Step 11: Draw answers on a scale
# Answers such as "agree" or "disagree" need their own chart. This reads the practice table of made-up course
# feedback and draws one bar for each question, with the middle answer in the centre. in_order= gives the
# answers from the lowest to the highest.
# matplotlib job: drawing diverging bars of Likert answers.
feedback = sdata.get_example("course_feedback")
answers = sdata.chart(feedback)
answers.draw_answer_bars(columns=["teaching", "materials", "pace"],
                         in_order=["strongly disagree", "disagree", "neutral", "agree", "strongly agree"])
answers.save("answers.png")


# ---- What you learned
# You can draw lines at a value or with a slope, shade bands and the places where a condition is true, draw
# error bars, a smooth line and side histograms, and draw answers on a scale such as "agree".
