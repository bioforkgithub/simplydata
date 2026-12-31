"""Chapter 18 of "Statistics with simplydata": time series and forecasts.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- smoothing and summing up a series
    Entry(
        keys=(),
        checklist=("AA01",),
        title="A summary of the last few rows: rolling totals, ranks and spreads",
        question="I have the rain of each month. How do I get the total of each month and the two months before "
                 "it?",
        idea=(
            "Say you have the rain of each month in three cities. A wet spell shows better in totals of 3 months "
            "than in single months. A rolling summary does this. At each row it takes a window: this row and a few "
            "rows before it. It sums up the window as a total, an average, a rank or a standard deviation. Then the "
            "window moves one row on. table.add_rolling_column adds the result as a new column. window= sets how "
            "many rows the window holds. Rows before the first full window stay empty, unless needs_at_least= allows "
            "fewer. centre=True puts each row in the middle of its window. A centred window also uses rows after the "
            "row. So it has no value for the latest rows until newer readings come in, and then the value changes. "
            "weights=\"exponential\" uses all earlier rows instead, the older ones counting less, and half_life= "
            "says how fast. window_shape= weighs the rows of each window, such as \"hann\", high in the middle. "
            "sorted_by= puts the rows in time order first. for_each_group_in= starts again in each group, such as "
            "each city. The window counts rows, not days. So the rows should be evenly spaced in time, with no gaps."
        ),
        use_when=(
            "You want a total, average, rank or spread of the last few readings at each row.",
            "The readings are evenly spaced in time, such as one a month, with no gaps.",
            "You want older readings to count less, with weights=\"exponential\".",
        ),
        not_when=(
            "You want a smooth curve through noisy readings. Use table.add_smoothed_column (this chapter).",
            "You want one summary for each calendar month or year. Use every= (next entry, this chapter).",
            "Some times have no row, so 3 rows are not 3 months. Use table.add_previous_value_column to check the "
            "steps first (next entry, this chapter).",
            "You want one summary of the whole column. Use table.find_summary_of (chapter 1).",
        ),
        code=("help:table.add_rolling_column",),
        reading=(
            "The first line says what \"rain_3_months\" holds. It is the rain of each month and the 2 months before "
            "it, added up for each city on its own. The table shows Sunnyvale first. January and February have no "
            "total, since they lack 2 months before them. March holds 52 mm, the rain of January to March. The next "
            "three columns use other summaries. \"rank_3\" gives the place of this month's rain among the last 3. In "
            "April it is 3: April was the wettest of February to April. \"spread\" is a standard deviation of the "
            "temperature, in which older months count less. With half_life=3, a month's weight halves every 3 "
            "months. \"smooth\" is a weighted average of the temperature, centred on each month. Its window holds 5 "
            "months. But a hann window gives the two outer months no weight, as the printout says. So each value "
            "mixes 3 months: half this month and a quarter each neighbour. It starts once 3 months are in the "
            "window. Its January value, 8.97, uses only January and February. So the ends rest on fewer months than "
            "the middle. In a report, write it like this. \"Rain was added up over moving windows of 3 months, for "
            "each city separately.\""
        ),
        references=("fpp3",),
        terms=("time series", "window", "rolling summary"),
        further=(
            "Picture a short frame that you slide along a row of numbers. The frame shows 3 numbers at a time.",
            "At each stop you write down one summary of what the frame shows. It might be their total or their "
            "average. Then you slide the frame one step on and do it again.",
            "This gives a new column. Each value sums up a few neighbours instead of one reading. Short ups and "
            "downs count for less, and longer spells stand out.",
            "Two things need care. At the start the frame is not yet full. And the frame counts rows, not days. If "
            "a month is missing, a frame of 3 rows covers 4 months.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("AA02", "AA03"),
        title="Last month, the change since, and totals per month: lags, differences and periods",
        question="How do I put last month's value next to this month's, work out the change, and sum days up into "
                 "months?",
        idea=(
            "Many questions about a series compare a reading with an earlier one. How much warmer is April than "
            "March? table.add_previous_value_column puts the value from the row before into a new column. That "
            "earlier value is called a lag. rows_back=2 takes the value 2 rows back instead. table.add_change_column "
            "works out the change from the row before. in_percent=True gives it as a percent of the earlier value. "
            "Taking these changes is called differencing. It is a common first step. A series that keeps rising "
            "becomes a series of changes that stays around one level. Later entries use this. Readings are often "
            "taken more often than you need. Daily sales may be wanted as monthly totals. every=\"month\" groups "
            "dates into calendar months, with for_each_group_in= naming the date column. It works with "
            "table.add_column, table.find_summary_of and table.find_average_of. All these words need the rows in "
            "time order. sorted_by= gives the order, and for_each_group_in= starts again in each group."
        ),
        use_when=(
            "You want last month's value, or the change since then, beside each reading.",
            "You want growth in percent from one reading to the next.",
            "You want totals, averages or shares for each calendar month, week or year.",
        ),
        not_when=(
            "You want a summary of the last few rows, not of one earlier row. Use table.add_rolling_column (previous "
            "entry, this chapter).",
            "You want to know how strongly each value goes with the one before. Use table.find_autocorrelation_of "
            "(this chapter).",
            "You want to know whether the changes still wander. Use table.check_steady_over_time on the change "
            "column (this chapter).",
        ),
        code=("help:table.add_previous_value_column", "help:table.add_change_column",
              "underneath:table.add_column every="),
        reading=(
            "The first part adds \"last_month\" to the weather table. Each row gets the temperature of the month "
            "before, in the same city. January has none, so its cell is empty. February holds 8.3, the January "
            "temperature of Sunnyvale. March holds 10.3, and so on. The second part works on the population of four "
            "countries, read every 2 years. \"growth\" is the change from the reading before, in percent. Applia "
            "grew from 12.0 to 12.6 million between 2000 and 2002. That is a growth of 5.00 %. From 2002 to 2004 it "
            "grew by 6.35 %. Note that each step here is 2 years, not 1. The third part works on daily sales. "
            "every=\"month\" groups the dates into calendar months. \"share\" is the sales of each row, one shop on "
            "one day, as a percent of the month's total of both shops. The line says only that the column was added. "
            "In a report, write it like this. \"Growth was the change in population from one count to the next, in "
            "percent.\""
        ),
        references=("fpp3",),
        terms=("lag", "differencing"),
        further=(
            "A lag is simply an earlier reading put next to the current one. Last month's sales next to this "
            "month's sales is a lag of one month.",
            "A difference is the change from that earlier reading. If sales went from 100 to 120, the difference "
            "is 20.",
            "Why bother? Many series climb year after year. Their changes often do not climb. They jump about one "
            "level instead. That makes the changes easier to study than the readings.",
            "Grouping by month is another common step. Daily numbers are noisy. Monthly totals show the bigger "
            "picture and are easier to compare.",
        ),
    ),
    Entry(
        keys=("table.add_smoothed_column", "nums.smooth"),
        checklist=("AA08",),
        title="Smoothing a noisy series: moving averages, running medians and the Savitzky-Golay filter",
        question="My sensor readings jump about. How do I get a smoother line that still shows the real ups and "
                 "downs?",
        idea=(
            "Say a sensor gives 200 readings a second. Each reading carries some noise. A smoother replaces each "
            "reading by a summary of its neighbours, so the noise shrinks. The plainest is the moving average: the "
            "average of 5 readings centred on each one. That is the default. test_method=\"median\" takes the "
            "median instead. A running median removes single spikes that an average would smear. "
            "test_method=\"savitzky-golay\" is the Savitzky-Golay filter. It fits a small curve in each window, and keeps the height of sharp peaks "
            "better than an average. test_method=\"exponential\" is exponential smoothing: a weighted average of "
            "past readings only, the newest counting most. Smoothing hides as well as shows. A wide window "
            "flattens real peaks and can shift them. A centred window uses later readings, so the newest values "
            "are missing or change when new data arrive. table.add_smoothed_column adds the smooth line as a new "
            "column, in the order of sorted_by=. nums.smooth does the same for a list of numbers."
        ),
        use_when=(
            "Readings are evenly spaced and noisy, and you want the shape under the noise.",
            "You want to remove single spikes, with test_method=\"median\".",
            "You want to keep the height of peaks, with test_method=\"savitzky-golay\".",
        ),
        not_when=(
            "You want a smooth curve with a band around it. Use test_method=\"loess\" with interval= (next entry, "
            "this chapter).",
            "The readings have a season and you want the trend without it. Use table.add_trend_and_season (this "
            "chapter).",
            "You want to forecast. A smoothed line is not a forecast. Use table.forecast (this chapter).",
            "You want a total of the last few readings. Use table.add_rolling_column (this chapter).",
        ),
        code=("help:table.add_smoothed_column", "help:nums.smooth", "underneath:nums.smooth"),
        reading=(
            "The first part smooths the sensor signal with a Savitzky-Golay filter. In each window of 11 readings it "
            "fits a curve of degree 2. The first and last 5 readings have no full window. They use the curve of the "
            "first or last window instead. The new column is \"signal_smoothed\". The Method line names the R "
            "function that gives the same numbers. The second part takes a running median of 5 readings. Its ends "
            "follow Tukey's rule. This one runs in R itself. The third part shows the default on ten numbers: 3, 5, "
            "4, 30, 6, 7, 5, 8, 6, 9. A moving average of 5 is centred on each number. So the first 2 and last 2 "
            "have no full window, and they stay empty. The spike of 30 is spread over its neighbours. To see them, "
            "look at the list it gives back. A running median would have removed it. In a report, write it like "
            "this. \"The signal was smoothed with a Savitzky-Golay filter (window of 11 readings, degree 2).\""
        ),
        references=("savitzky1964", "tukey1977", "fpp3"),
        terms=("smoother", "moving average", "running median", "Savitzky-Golay filter", "exponential smoothing"),
        further=(
            "Think of a shaky hand drawing a line. The line wobbles, but you can still see where it is going. A "
            "smoother tries to draw that steady line.",
            "It does so by looking at neighbours. Each reading is replaced by a mix of itself and the readings "
            "around it. Random ups and downs then partly cancel.",
            "There is a price. The wider the mix, the smoother the line, but sharp real peaks get flattened too. "
            "So a smoother can hide a short event that really happened.",
            "Also, a mix centred on a reading needs readings after it. For the newest reading those do not exist "
            "yet. So the end of a smooth line is the least sure part.",
        ),
    ),
    Entry(
        keys=('table.add_smoothed_column test_method="kernel"', 'table.add_smoothed_column test_method="loess", '
              'interval='),
        checklist=(),
        title="A smooth curve with a band, or along uneven steps: loess and kernel regression",
        question="How do I draw a smooth curve through my readings, with a band that shows how sure it is?",
        idea=(
            "The smoothers of the previous entry need evenly spaced readings. Two more do not. "
            "test_method=\"loess\" fits a small curve around each point, using the nearest 75 % of the readings. "
            "Nearer readings count more. It is R's loess, met in chapter 7. interval=95 adds a 95 % confidence "
            "band: two more columns, its low and high ends. The band shows where the true smooth curve could lie. "
            "It does not show where single new readings will fall. test_method=\"kernel\" is kernel regression. "
            "Each value becomes a weighted average of nearby values, with nearer values counting more. Here a "
            "small straight line is fitted around each point. The width of the neighbourhood is chosen from the "
            "data by cross-validation (chapter 9). smoothness= sets it yourself. With kernel regression, "
            "sorted_by= can be any number column, with repeats and uneven steps. So it also smooths one column "
            "against another, such as days in hospital against age. Neither method knows that time runs one way. "
            "Both use readings on both sides of each point."
        ),
        use_when=(
            "You want a smooth curve through readings that may be unevenly spaced.",
            "You want a confidence band around the curve, with test_method=\"loess\" and interval=.",
            "You want to smooth one number column against another, with test_method=\"kernel\".",
        ),
        not_when=(
            "You want a straight line or a named curve with its numbers. Use table.fit_line or table.fit_curve "
            "(chapter 7).",
            "You want to forecast past the last reading. Use table.forecast (this chapter).",
            "The readings are evenly spaced, and you only want the noise reduced. Use the moving average of "
            "table.add_smoothed_column (this chapter).",
        ),
        code=('underneath:table.add_smoothed_column test_method="kernel"',
              'underneath:table.add_smoothed_column test_method="loess", interval='),
        reading=(
            "The first part smooths the days in hospital of the practice table \"trial\" against age. This is not a "
            "time series. It shows that kernel regression works for any number column. The Method line gives the "
            "width chosen by cross-validation: 11.38 years. So each smooth value comes from a small straight line, "
            "with most of the weight on patients within about 11 years either side. A very large width would mean "
            "that one straight line fits best. The second part keeps flask A of the practice table \"culture\". It "
            "smooths the cloudiness of the bacteria against the hour by loess. Three columns are added: the smooth "
            "curve, and the low and high ends of its 95 % band. The line names the settings: the nearest 75 % of the "
            "readings and local curves of degree 2. The width of the band uses a t value with loess's own degrees of "
            "freedom, as in R. In a report, write it like this. \"The growth curve was smoothed by loess (span 0.75, "
            "degree 2) with a 95 % confidence band.\""
        ),
        references=("cleveland1988", "li2004", "racine2004"),
        terms=("kernel regression",),
        further=(
            "Picture a torch that you move along the readings. Its light is brightest in the middle and fades to "
            "the sides.",
            "At each point you take an average of the lit readings. Bright readings count a lot, dim ones a little. "
            "That average is the smooth value there.",
            "The width of the beam matters most. A narrow beam follows every wiggle. A wide beam gives a calm "
            "curve that may miss real bends.",
            "Loess goes one step further. Instead of an average, it fits a small curve under the light. That "
            "follows bends better. Its band says how much the curve itself could move with other readings.",
        ),
    ),
    # ---------------------------------------------------------------- trend and season
    Entry(
        keys=("table.find_trend_of",),
        checklist=("C19", "AA14"),
        title=(
            "Is there a rise or fall over time: the Mann-Kendall test and Sen's slope"
        ),
        question="Have the visitors to the museum gone up over the years, and by how much per year?",
        idea=(
            "Take every pair of readings, an earlier one and a later one. Count the pairs in which the later reading "
            "is higher. Then count those in which it is lower. If the series has no trend, the two counts should be "
            "about equal. The Mann-Kendall test asks whether the gap between them could be chance. It uses only "
            "which reading of each pair is larger, not by how much. So outliers and lopsided values do it little "
            "harm. Sen's slope gives the size of the trend. For every pair it works out the slope, the change per "
            "step of time. Sen's slope is the median of all these slopes. A few odd readings barely move it. Sen's "
            "slope describes the past. It is a robust slope, not a forecast. Both assume that the readings are "
            "independent. A season breaks this. repeats_every=\"year\" gives the seasonal Mann-Kendall test instead. "
            "It compares each month only with the same month in other years. That takes out the season, but not a "
            "link between one month and the next. Without "
            "repeats_every=, simplydata checks the readings for a link with the one before. When it finds one, a "
            "note warns that the p-value may be too small."
        ),
        use_when=(
            "You want to know whether a series keeps rising or falling, without assuming a straight line.",
            "The readings may be lopsided or hold outliers.",
            "The readings have a season, and you add repeats_every= to compare like with like.",
        ),
        not_when=(
            "Neighbouring readings are strongly alike, with or without a season. The p-value is then too small, and "
            "the "
            "modified Mann-Kendall test of Hamed and Rao, which allows for this, is not in simplydata yet. Look "
            "first with table.find_autocorrelation_of (this chapter).",
            "The level jumps once instead of changing steadily. Use table.find_change_points_in (this chapter).",
            "You want the trend as a smooth curve. Use table.add_trend_and_season (this chapter).",
            "You want to predict future values. Use table.forecast (this chapter).",
        ),
        code=("help:table.find_trend_of",),
        reading=(
            "Each museum gets its own line. The visitors to Harbour Museum rise by 83.6 a year. That is the seasonal "
            "Sen's slope: the median of the slopes per year, each month compared only with the same month in other "
            "years. Say there were truly no trend. Then a trend this steady would turn up in fewer than 1 study in "
            "10,000 (seasonal Mann-Kendall, p < 0.0001). Hill Gallery rises by 30.5 a year, also with p < 0.0001. "
            "The Method line warns that the p-value assumes the readings are independent, from month to month and "
            "from year to year. simplydata does not check that here. If a high month tends to follow a high month, "
            "the p-value is too small. The seasonal slope comes without an interval. Without "
            "repeats_every=, the word gives the plain test, with a 95 % interval for the slope. It then checks the "
            "link with the reading before. These 12 years are a short series. A rise over 12 years could still be "
            "part of a longer cycle. In a report, write it like this. \"Visitors to Harbour Museum rose by 83.6 a "
            "year (seasonal Sen's slope; seasonal Mann-Kendall test, p < 0.0001).\""
        ),
        references=("mann1945", "sen1968", "hirsch1982", "hamed1998"),
        terms=("Mann-Kendall test", "Sen's slope", "seasonal Mann-Kendall test", "season"),
        further=(
            "Say you weigh yourself every Monday for a year. Some weeks the scale goes up, some weeks down. Is there "
            "a real rise under all that?",
            "One simple way is to compare pairs of weeks. Take any two weeks. Is the later one heavier or lighter? "
            "Do this for every pair. If you are slowly gaining weight, later is heavier much more often than lighter.",
            "This only uses which week of each pair is heavier, not by how much. One odd week cannot pull it far.",
            "The size of the rise comes from the same pairs. Each pair gives a slope. The middle slope of all of "
            "them is a fair summary of how fast things changed.",
        ),
    ),
    Entry(
        keys=("nums.remove_trend",),
        checklist=(),
        title="Taking the trend away: detrending",
        question="My readings drift slowly upwards. How do I take that drift out, so that I can study what is left?",
        idea=(
            "Say a sensor slowly warms up, so its readings drift upwards. You want to study the quick ups and "
            "downs, not the drift. nums.remove_trend fits the best straight line through the numbers by least "
            "squares. Then it takes that line away. What is left are the residuals: each number minus the line. "
            "They go up and down around 0. This is detrending. test_method=\"average\" takes away only the "
            "average. breaks= fits a separate line to each piece, starting new lines at the positions you give. "
            "Detrending assumes the trend is a straight line. If the trend bends, a straight line leaves part of "
            "it behind. Detrending changes what later methods see. The autocorrelation of a trending series stays "
            "high for many rows back. After detrending it shows the shorter memory under the trend. Differences "
            "do a similar job in another way. Detrending is a step before other methods. It is not a test that a "
            "trend is real. The numbers are taken in order, one step apart, with no empty values."
        ),
        use_when=(
            "A slow, roughly straight drift hides the quicker ups and downs you want to study.",
            "You plan to look at autocorrelation or cycles, and a trend would swamp them.",
            "The drift changes at known places, and you give breaks=.",
        ),
        not_when=(
            "You want to know whether the trend is real, and how steep. Use table.find_trend_of (this chapter).",
            "The trend bends, or the series has a season. Use table.add_trend_and_season (this chapter).",
            "The series wanders with no fixed line. Taking changes works better: table.add_change_column (this "
            "chapter).",
        ),
        code=("help:nums.remove_trend", "underneath:nums.remove_trend"),
        reading=(
            "The first part takes the straight-line drift out of the sensor signal. The line says only what was "
            "done: the least-squares straight line was taken away. The Method line names the same step in SciPy and "
            "in R. The second part does the same on eight numbers: 2, 4, 3, 7, 6, 9, 8, 12. They climb steadily. "
            "After detrending they go up and down around 0, and the climb is gone. The word gives back the new "
            "numbers, so later words can use them. To see them, look at the list it gives back. Nothing here says "
            "whether the drift was real. For that, use table.find_trend_of (this chapter). Nor does it say whether a "
            "straight line was the right shape. Draw the numbers before and after to check. In a report, write it "
            "like this. \"A least-squares straight line was removed from the signal before its cycles were studied.\""
        ),
        references=("shumway2017",),
        terms=("detrending",),
        further=(
            "Imagine a child on a swing inside a moving lift. From outside, you see the child rise and fall, and "
            "also climb with the lift.",
            "If you want to study the swing, the climb gets in the way. Take the climb away and only the swing is "
            "left.",
            "Detrending does this with numbers. It finds the steady climb, a straight line, and subtracts it. What "
            "is left shows the quicker movements.",
            "This only works if the climb really is steady. If the lift speeds up and slows down, a straight line "
            "takes away too little at some times and too much at others.",
        ),
    ),
    Entry(
        keys=("table.add_trend_and_season", "draw_trend_and_season"),
        checklist=("AA06",),
        title="Trend, season and the rest: seasonal decomposition by STL",
        question="My monthly visitors rise over the years and peak every summer. How do I separate the long rise "
                 "from the yearly pattern?",
        idea=(
            "Monthly visitors to a museum often do two things at once. They rise slowly over the years, and they "
            "peak every summer. table.add_trend_and_season splits the column into three new columns. The trend is "
            "the slow movement. The season is the pattern that repeats every cycle, here every 12 months. The rest "
            "is what is left. Added up, the three give the column back. This split is a decomposition. The default "
            "method is STL, season and trend by loess. repeats_every=\"year\" says how long one cycle is. "
            "season_window=7 lets the season change slowly from year to year. \"fixed\" keeps it the same every "
            "year. robust=True keeps a few odd months from pulling the trend much. STL needs more than 2 full "
            "cycles, and more are better. The split is a description, not a cause. It does not say why visitors peak "
            "in summer. Nor does it prove that the trend will go on. draw_trend_and_season draws the column and its "
            "three parts in four panels."
        ),
        use_when=(
            "Readings are evenly spaced and show a pattern that repeats, such as every year.",
            "You want to see the trend without the season, or the season without the trend.",
            "You have several full cycles, ideally many.",
        ),
        not_when=(
            "You want a number and a p-value for the trend. Use table.find_trend_of with repeats_every= (this "
            "chapter).",
            "You want to forecast. Use table.forecast with repeats_every= (this chapter).",
            "There is no repeating pattern. Use table.add_smoothed_column for the trend alone (this chapter).",
            "No more than 2 full cycles were measured. A season cannot be told apart from noise then. Use "
            "table.add_smoothed_column (this chapter).",
        ),
        code=("help:table.add_trend_and_season", "help:draw_trend_and_season"),
        reading=(
            "The first part splits the visitors of each museum. For Harbour Museum the season moves visitors from "
            "-263 to +457. So the quietest month of a year has at most about 263 fewer visitors than the trend, and "
            "the busiest at most 457 more. The trend goes from 1203 to 2248 over the 12 years. The rest has a "
            "standard deviation of 43.8. That is small next to the season, so trend and season explain most of the "
            "ups and downs. Hill Gallery has a smaller season, from -127 to +220. The table shows the first rows "
            "with the new columns. The chart shows Harbour Museum in four panels. The trend climbs throughout, a "
            "little faster near the end. The season looks much the same every year. The rest shows no clear pattern. "
            "In a report, write it like this. \"An STL decomposition (season window 7) split visitors into a trend, "
            "which rose from 1203 to 2248, and a yearly season.\""
        ),
        references=("cleveland1990", "fpp3"),
        terms=("decomposition", "STL"),
        further=(
            "Ice-cream sales rise in summer and fall in winter. They may also grow year by year as a shop gets "
            "known. One line of sales mixes these two stories.",
            "A decomposition pulls them apart. One part is the slow growth over the years. One part is the yearly "
            "rhythm. The last part is everything else: the odd hot day, a closed week, plain chance.",
            "Seeing the parts apart makes each one easier to judge. Is the growth slowing? Is the summer peak "
            "getting bigger?",
            "But the parts are only a description. They do not tell you why sales change. And the trend part is "
            "least sure at both ends, where there is less data around it.",
        ),
    ),
    # ---------------------------------------------------------------- does the series remember its past?
    Entry(
        keys=("table.find_autocorrelation_of", "nums.find_autocorrelation"),
        checklist=("AA04", "AA09"),
        title="Is each reading like the ones before it: autocorrelation and the Ljung-Box test",
        question="Is each sensor reading linked to the readings just before it, and how far back does the link "
                 "reach?",
        idea=(
            "Put each reading next to the reading one row back, and find the correlation of the two columns. That is "
            "the autocorrelation 1 row back. Do it again 2 rows back, 3 rows back, and so on. "
            "table.find_autocorrelation_of gives these correlations, with a noise band. The band shows how far they "
            "could stray by chance if the readings were pure noise. Even then, about 1 correlation in 20 falls "
            "outside the band. So one bar just outside means little. A pattern that repeats every 12 rows shows as a "
            "high correlation 12 rows back. A series with a trend keeps high correlations for many rows back. That "
            "hides the shorter memory. Taking out the trend, or taking differences, first changes what it shows. "
            "show=\"partial\" gives the partial autocorrelation. It is the link that many rows back that is left "
            "once the links over fewer rows back are taken out. The Ljung-Box test asks whether all the correlations "
            "together could be chance. The readings must be evenly spaced and filled in. nums.find_autocorrelation "
            "does the same for a list of numbers."
        ),
        use_when=(
            "Readings are evenly spaced in time, and you want to know how far back they are linked.",
            "You check whether the leftovers of a model are still linked in time.",
            "You look for a repeating pattern, such as every 12 months.",
        ),
        not_when=(
            "You want a picture of the correlations. Use chart.draw_autocorrelation_bars (next entry, this "
            "chapter).",
            "You want the link between two different columns over time. Use chart.draw_cross_correlation_bars "
            "(this chapter).",
            "The readings have a strong trend and you want the short memory. Take the trend away first with "
            "nums.remove_trend (this chapter).",
            "You want to know whether nearby places are alike. Use x= and y= for Moran's I (chapter 19).",
        ),
        code=("help:table.find_autocorrelation_of", "underneath:nums.find_autocorrelation"),
        reading=(
            "The sensor signal is most like itself 1 row back, with a correlation of 0.788. All 10 correlations lie "
            "outside the noise band, which reaches 0.0620 either side of zero. So each reading is strongly linked to "
            "the ones just before it. The Ljung-Box test checks all 10 together. Say the readings were truly not "
            "linked. Then this much correlation would turn up in fewer than 1 study in 10,000 (p < 0.0001). The "
            "second part uses the numbers word with its default: 30 rows back for 1000 readings. 28 of the 30 "
            "correlations lie outside the band. The signal holds cycles, so its correlations rise and fall with "
            "them. In a report, write it like this. \"The readings were strongly autocorrelated (0.788 one reading "
            "back; Ljung-Box test up to 10 rows back, p < 0.0001).\""
        ),
        references=("ljung1978", "bartlett1946", "fpp3"),
        terms=("autocorrelation", "noise band", "partial autocorrelation", "Ljung-Box test"),
        further=(
            "Today's weather is a good guess for tomorrow's. Warm days tend to follow warm days. That is a link "
            "between a reading and the one before it.",
            "Autocorrelation measures this link. It is the correlation of a series with itself, shifted by one step, "
            "or two, or more.",
            "Why does it matter? Most tests of earlier chapters treat each row as new information. Linked readings "
            "are partly repeats. So those tests feel surer than they should be.",
            "The band around zero shows what pure noise would give. Even pure noise pokes outside the band now and "
            "then, about 1 bar in 20.",
        ),
    ),
    Entry(
        keys=("draw_autocorrelation_bars", "draw_lag_dots"),
        checklist=(),
        title="Seeing the memory of a series: autocorrelation bars and lag dots",
        question="How do I see at a glance how far back a series is linked, and whether it repeats every year?",
        idea=(
            "chart.draw_autocorrelation_bars draws the correlations of the previous entry as bars. Across are the "
            "rows back, up the correlation. Dashed lines mark the band of random noise. Bars inside the band are "
            "what noise could give. A slow fall over many rows back points to a trend. Bars that rise again at 12 "
            "rows back point to a yearly season. chart.draw_lag_dots draws a lag-dot chart: each value against the value some "
            "rows earlier. rows_back=[1, 12] gives one colour for 1 row back and one for 12. A dashed line marks equal "
            "values. Dots near that line mean each value is like the earlier one. A round cloud means no link. A "
            "curved cloud shows a link that a correlation would miss. Both charts need the rows in time order, "
            "given by sorted_by=. Both show one series, so keep one group first, as the examples do with one "
            "museum."
        ),
        use_when=(
            "You want to see how far back a series is linked, and whether it repeats.",
            "You want to check by eye whether the link with earlier values is straight or curved.",
            "You show the memory of a series in a report.",
        ),
        not_when=(
            "You want the numbers and the Ljung-Box test. Use table.find_autocorrelation_of (this chapter).",
            "You want the link between two columns over time. Use chart.draw_cross_correlation_bars (next entry, "
            "this chapter).",
            "The table holds several series, such as two museums. Keep one with table.keep_rows_where first, "
            "as the examples do (this chapter).",
        ),
        code=("help:draw_autocorrelation_bars", "help:draw_lag_dots"),
        reading=(
            "The code keeps Harbour Museum, 144 months. The bar chart shows 21 rows back. The first bar is highest, "
            "at 0.889. The bars fall to a low near 6 months back, and rise to a peak at 12. Then they fall to their "
            "lowest, near 18. Every bar stays above zero, because of the trend. This is a yearly season on top of a "
            "rising trend. 18 of the 21 bars lie outside the band. Only the bars 17 to 19 months back lie inside. "
            "The lag-dot chart shows each month against the month before, in one colour, and against the same month "
            "a year before, in another. Both clouds lie close to the dashed line, the one for a year back more "
            "tightly. Last month and last year are both good guides to this month. The dots for a year back sit a "
            "little above the line. A year later, visitors are a little higher: the trend. In a report, write it "
            "like this. \"Figure 1 shows the autocorrelation of monthly visitors, with peaks 1 and 12 months back.\""
        ),
        references=("fpp3", "bartlett1946"),
        terms=("lag-dot chart",),
        further=(
            "A bar chart of the autocorrelation is like a memory chart. Tall bars mean a strong link with that many "
            "steps back. Short bars mean little link.",
            "Look at the shape, not single bars. Bars that shrink slowly mean the series drifts up or down for long "
            "stretches. A bar that pops up again at 12 months means each month is like the same month last year.",
            "The lag dots show one link in full. Each dot pairs a reading with an earlier one. If they line up "
            "along the diagonal, the past is a good guide to the present.",
        ),
    ),
    Entry(
        keys=("draw_cross_correlation_bars",),
        checklist=("AA05",),
        title="Does one series follow another: cross-correlation",
        question="A second sensor seems to copy the first one a moment later. How long is the delay?",
        idea=(
            "Two series measured side by side can be linked with a delay. A river rises a day after heavy rain. "
            "Cross-correlation finds such delays. It shifts the second series by 1 row, 2 rows and so on, both "
            "ways. At each shift it finds the correlation of the two. chart.draw_cross_correlation_bars draws "
            "them as bars, with a band of random noise. A high bar at shift 6 means the second series follows the "
            "first 6 rows later. A high bar at a minus shift means the second comes first. Two series with trends "
            "or cycles give high bars at many shifts, even with no real link. Taking out the trend first helps. "
            "About 1 bar in 20 lies outside the band by chance alone. A high bar does not show that one series "
            "causes the other. Both may follow a third thing. The rows must be evenly spaced, given by sorted_by=. "
            "rows_back= sets the largest shift."
        ),
        use_when=(
            "You have two series measured at the same evenly spaced times.",
            "You want to know whether one follows the other, and by how many steps.",
            "You want to see the link at every shift in one chart.",
        ),
        not_when=(
            "You want the link of one series with its own past. Use chart.draw_autocorrelation_bars (this "
            "chapter).",
            "You want a test of whether one series helps predict another. Use table.forecast with show=\"what "
            "helps predict\" (this chapter).",
            "The two columns are not in time order. Use table.find_correlation_between (chapter 7).",
        ),
        code=("help:draw_cross_correlation_bars",),
        reading=(
            "The chart has 41 bars, for shifts from -20 to +20. The tallest stands at shift 6, with a correlation of "
            "0.974. So \"vibration\" follows \"signal\" 6 rows later. At 200 readings a second, that is 3 "
            "hundredths of a second. That matches how the practice table was made. 39 of the 41 bars lie outside the noise band, "
            "which reaches 0.0620 either side of zero. Most of them are not separate links. The signal holds slow cycles, so "
            "the correlation rises and falls with the shift. That is why the bars at large minus shifts are "
            "strongly negative. The Method line says how the shift is counted, as R's ccf with the sign turned "
            "round. It also warns that a correlation does not show cause. In a report, write it like this. \"The "
            "cross-correlation of the two sensors peaked at a shift of 6 readings (r = 0.974).\""
        ),
        references=("shumway2017",),
        terms=("cross-correlation",),
        further=(
            "Think of thunder and lightning. You see the flash, and the bang follows a few seconds later. If you "
            "wrote down both every second, the bangs would copy the flashes with a delay.",
            "Cross-correlation looks for such a delay. It slides one record along the other. At each slide it asks "
            "how well the two line up.",
            "The slide where they line up best gives the delay. But beware. Two records that both rise all day "
            "line up at every slide. A shared trend is not a link.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("AA07",),
        title="Which cycles are in a series: the periodogram and the Lomb-Scargle periodogram",
        question="My sensor seems to hum and wobble. Which cycles are in it, and how fast are they?",
        idea=(
            "Any series can be built from waves of different speeds. A slow wave might repeat 5 times a second, a "
            "fast one 50 times. The number of repeats per unit of time is the frequency of a cycle. The periodogram "
            "shows how much of the spread of the readings each frequency carries. A tall peak means a strong cycle "
            "at that speed, though one lone peak can be noise. table.find_spectrum_of names the strongest cycles. "
            "chart.draw_spectrum draws the "
            "periodogram. sorted_by= gives the time column, which also sets the units. The readings must be evenly "
            "spaced. For uneven times, test_method=\"lomb-scargle\" gives the Lomb-Scargle periodogram, run in R. "
            "Each bar of a periodogram is noisy, however long the series. In a short series a real cycle has little "
            "time to build a tall peak, so it can drown in the noise. test_method=\"welch\" averages the "
            "periodograms of pieces of the series. That makes it calmer, at the cost of detail. A trend puts a large "
            "peak at the slowest frequencies. Take it away first if you care about cycles."
        ),
        use_when=(
            "You want to know which repeating cycles a series holds, and how fast they are.",
            "The readings are many and evenly spaced, or you use test_method=\"lomb-scargle\" for uneven ones.",
            "You want to check whether a cycle you expect, such as a yearly one, is really there.",
        ),
        not_when=(
            "You want one known season taken out. Use table.add_trend_and_season (this chapter).",
            "The series is short, a few cycles at most. The periodogram is then too noisy. Use "
            "table.find_autocorrelation_of (this chapter).",
            "The series has a strong trend. Take it away first with nums.remove_trend (this chapter).",
        ),
        code=("help:draw_spectrum",),
        reading=(
            "The sensor was read 200 times a second for 5 seconds. The strongest cycle has a frequency of 5 per "
            "second. It repeats every 0.2 seconds. The next strongest are 20 and 50 per second. That matches how "
            "the practice table was made: two cycles and a hum. The Method line gives the scaling. The powers add "
            "up to the variance of the readings, as twice R's spec.pgram. The chart shows the periodogram. Three "
            "tall peaks stand out at 5, 20 and 50. Many small bumps lie between them. Those are noise, and they "
            "would change with other readings. With 1000 readings, the three peaks are clear. In a short series "
            "they could drown in the bumps. In a report, write it like this. \"The periodogram of the signal "
            "showed peaks at 5, 20 and 50 cycles per second.\""
        ),
        references=("shumway2017", "welch1967", "lomb1976", "scargle1982"),
        terms=("frequency of a cycle", "periodogram", "Lomb-Scargle periodogram"),
        further=(
            "A chord on a piano is several notes at once. Your ear hears one sound, but a tuner can pick out each "
            "note.",
            "A periodogram does the same for a series of readings. It looks for waves of each speed and says how "
            "strong each one is.",
            "A tall peak suggests a wave of that speed, such as a daily rhythm or a machine's hum.",
            "Short records make this hard. With only a few repeats, chance bumps look like real waves. The more "
            "cycles you have, the clearer the true peaks become.",
        ),
    ),
    # ---------------------------------------------------------------- is it steady, did it change?
    Entry(
        keys=("table.check_steady_over_time",),
        checklist=("AA10",),
        title="Does a series stay steady, or wander off: the ADF and KPSS tests",
        question="Does my sensor signal stay around one level, or does it drift away and never come back?",
        idea=(
            "Some series go up and down around one level and always come back. Others wander off like a walker who "
            "takes each step from where the last one ended. A steady series, which textbooks call stationary, keeps "
            "the same average and spread over time. A series that wanders this way is said to have a unit root. Many "
            "time-series methods assume a steady series. table.check_steady_over_time runs two tests that start from "
            "opposite claims. The augmented Dickey-Fuller test, or ADF test, starts from the claim that the series "
            "wanders. Augmented means that it also looks a few rows back. A small p-value says steady. The KPSS test "
            "starts from the claim that the series is steady. A small p-value says it wanders. So the two can "
            "disagree. When both p-values are large, the data cannot tell. around=\"straight line\" asks about "
            "steadiness around a rising or falling line instead of one level. A series that wanders often becomes "
            "steady after taking changes. Both tests run in R. The readings must be evenly spaced and filled in."
        ),
        use_when=(
            "You plan a method that assumes a steady series, such as ARIMA without differences.",
            "You want to know whether to take changes before modelling.",
            "You want both tests read together, so that their answers check each other.",
        ),
        not_when=(
            "The level jumps at one point. Plain tests can mistake a jump for wandering. Use "
            "test_method=\"one break\" (next entry, this chapter).",
            "You want to find where the level jumps. Use table.find_change_points_in (this chapter).",
            "You want to know whether two wandering series wander together. Give "
            "table.check_steady_over_time a list of columns (this chapter).",
            "The series is short. Both tests then have little power and often cannot tell. Use what you know of "
            "the process, and table.find_autocorrelation_of (this chapter).",
        ),
        code=("help:table.check_steady_over_time",),
        reading=(
            "The sensor signal looks steady around one level. ADF gives p < 0.0001. Say the signal truly wandered. "
            "Then a result this far towards steady would turn up in fewer than 1 study in 10,000. KPSS gives p = "
            "0.095. Say the signal were truly steady. Then a result this far towards wandering would turn up in "
            "about 10 of 100 studies. So KPSS finds no clear sign of wandering, but 0.095 sits near the top of its "
            "table. The signal also holds a slow drift, which entry 6 took out. around=\"straight line\" asks about "
            "steadiness around such a line. The second line states the question both tests asked: steady around one "
            "level. The Method line names the R functions and how many rows back ADF uses. The KPSS p-value comes "
            "from published tables. They cover only a range of p-values. A value past either end is shown as below "
            "or above that end. In a report, write it like this. \"The ADF test pointed to a signal that stays "
            "around a steady level (p < 0.0001). The KPSS test could not rule that out (p = 0.095).\""
        ),
        references=("dickey1979", "said1984", "kwiatkowski1992", "mackinnon1996"),
        terms=("steady series", "unit root", "ADF test", "KPSS test"),
        further=(
            "Picture a dog on a lead tied to a post. It runs about, but it always stays near the post. That is a "
            "steady series.",
            "Now picture a dog with no lead. Each step starts from where the last one ended. Over time it can end "
            "up anywhere. That is a series that wanders.",
            "The two can look alike over a short time. Tests help, but they have little power with few readings.",
            "That is why two tests are used. One starts from steady, the other from wandering. When they agree, you "
            "can be fairly sure. When they disagree, or both say nothing, the data cannot tell.",
        ),
    ),
    Entry(
        keys=('table.check_steady_over_time test_method="one break"',
              'table.check_steady_over_time test_method="range", "leybourne"'),
        checklist=(),
        title="Other checks of steadiness: Zivot-Andrews, the range test and Leybourne-McCabe",
        question="The usual tests may be fooled by a jump or by odd readings. Are there other checks of whether my "
                 "series is steady?",
        idea=(
            "The ADF test can be fooled by a jump. A series that is steady but jumps once to a new level can look "
            "as if it wanders. test_method=\"one break\" runs the Zivot-Andrews test. It is an ADF test that allows "
            "one jump, placed where it speaks most for steadiness. A small p-value says steady, with one jump. "
            "The printout says where the jump was placed. A jump placed by the test is not proof that one "
            "happened. test_method=\"range\" is the range unit-root test. A series that wanders keeps setting new "
            "highs and lows, so the test counts them. Outliers and odd shapes harm it little. "
            "test_method=\"leybourne\" is the Leybourne-McCabe test. Like KPSS, it starts from the claim of a "
            "steady series. It allows each reading to depend on the ones before it. These tests ask slightly "
            "different questions. So they can disagree on the same series. They run in statsmodels, with no R."
        ),
        use_when=(
            "You suspect one jump in the level, and want a test of steadiness that allows for it.",
            "Odd readings or a lopsided shape might fool the ADF test.",
            "You want a second opinion after the ADF and KPSS tests.",
        ),
        not_when=(
            "You want the place and size of the jumps. Use table.find_change_points_in (this chapter).",
            "You want the usual pair of tests. Use table.check_steady_over_time without test_method= (this "
            "chapter).",
            "There may be several jumps. These tests allow at most one. Look with table.find_change_points_in "
            "first (this chapter).",
        ),
        code=('underneath:table.check_steady_over_time test_method="one break"',
              'underneath:table.check_steady_over_time test_method="range", "leybourne"'),
        reading=(
            "The Zivot-Andrews test says the sensor signal looks steady. Say the signal truly wandered. Then a "
            "result this far towards steady would turn up in fewer than 1 study in 10,000. The printout says p below "
            "0.00001, the end of its table. It placed its break at time 3.375 seconds. That place is just where the "
            "test found the break that speaks most for steadiness. The practice table has no real jump. So this "
            "example shows only how the test reads a series without one. The range test also says steady (p below "
            "0.01, the end of its table). The Leybourne-McCabe test says the signal wanders (p < 0.0001). Say the "
            "signal were truly steady. Then this result would turn up in fewer than 1 study in 10,000. So the tests "
            "disagree on the same series. This signal holds strong cycles at 5, 20 and 50 per second. "
            "Leybourne-McCabe fits a short model of the readings before. That model may miss such fast cycles, and "
            "then the test calls them wandering. When tests disagree, report all of them. Then say which question "
            "each one answers. In a report, write it like this. \"ADF, Zivot-Andrews and the range test pointed to a "
            "steady signal, and KPSS did not contradict them. The Leybourne-McCabe test pointed to a wandering one "
            "(p < 0.0001).\""
        ),
        references=("zivot1992", "leybourne1994", "aparicio2006"),
        terms=("Zivot-Andrews test", "range unit-root test", "Leybourne-McCabe test"),
        further=(
            "Picture a lake whose level is steady for years. Then a new dam raises it by a metre, and it is steady "
            "again at the new height.",
            "A test that expects one level all along gets confused. The lake seems to wander, because it never "
            "returns to the old level.",
            "A test that allows one jump sees the truth: two steady stretches. But it will always find some place "
            "for a jump. Finding one does not prove a dam was built.",
            "Each test of steadiness has its own blind spots. Using a few side by side shows where they agree.",
        ),
    ),
    Entry(
        keys=("table.find_change_points_in",),
        checklist=("AA15",),
        title="Where did the level jump: change points by PELT",
        question="Did the nitrate in the river drop at some point, and when?",
        idea=(
            "Say nitrate in a river runs near 4 mg/L for over a year, then near 2.7. The point where the level jumps "
            "is a change point. table.find_change_points_in splits the readings into pieces, each with its own "
            "average. It uses PELT, which searches all ways of cutting the series quickly and exactly. Each extra "
            "cut must pay a price, the change-point penalty. The default penalty is MBIC, a stricter form of BIC and "
            "the default of R's changepoint package. penalty=\"aic\" is smaller, so it finds as many points or more. "
            "change=\"average and spread\" lets the spread jump too. The method finds the points that its model and "
            "penalty allow. A smaller penalty finds more points, and a larger one fewer. A found point is not proof "
            "of a real event. It only says that the average looks different on the two sides. Linked neighbouring "
            "readings can look like small jumps. based_on=\"ranks\" runs Pettitt's test of a single change point instead "
            "(next entry)."
        ),
        use_when=(
            "You expect the level of a series to jump, but do not know when.",
            "You want each stretch between jumps, with its average.",
            "You want the same answer as R changepoint, with a known penalty.",
        ),
        not_when=(
            "You know the date of the change and want its size. Use table.fit_line with changes_at= (this "
            "chapter).",
            "The level changes slowly, not in jumps. Use table.find_trend_of (this chapter).",
            "You want a p-value for one change point. Use based_on=\"ranks\" (Pettitt's test, next entry), or "
            "changes_at= if the date is known (this chapter).",
        ),
        code=("help:table.find_change_points_in", "underneath:table.find_change_points_in"),
        reading=(
            "The first part searches the nitrate of each river station. Station A has no change point. Its average "
            "stays near 3.29. Station B changes once. Its average is 4.13 up to 2025-03-31, then 2.67 from "
            "2025-04-01 on. A new treatment works opened there that day, as the practice table describes. Here the "
            "method found the right day. The Method line names the R call, with the MBIC penalty. It also says how "
            "simplydata sizes the noise first, a step that is its own choice. The second part searches 20 readings "
            "typed into the code. They run near 1.00 for 10 readings, then near 1.40. The search finds one change, "
            "after reading 9. The printout counts from 0, so that is the 10th reading. In a report, write it like "
            "this. \"A PELT search (MBIC penalty) found one change point at Station B. Mean nitrate fell from 4.13 "
            "to 2.67 mg/L on 2025-04-01.\""
        ),
        references=("killick2012", "zhang2007", "killick2014"),
        terms=("change point", "PELT", "change-point penalty"),
        further=(
            "Picture a factory that makes bolts. One day a machine is reset, and from then on the bolts are a "
            "little longer. On a chart of lengths, the line steps up.",
            "A change-point search looks for such steps. It tries cutting the series in many places. It keeps the "
            "cuts that make each piece flat inside.",
            "Each cut has a cost. Without a cost, the search would cut everywhere and call every wobble a step.",
            "The size of the cost decides how many steps you find. So the answer depends on a setting, and a step "
            "found is a hint to check, not a proof.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E1: AA15 (Pettitt's test)
    Entry(
        keys=('table.find_change_points_in based_on="ranks"',),
        checklist=(),
        title="Did the level change once, beyond chance: Pettitt's test",
        question="Did the yearly flow of the Nile drop once, and when? Could chance alone give a split this clear?",
        idea=(
            "Say a river runs high for years, then drops and stays lower. Pettitt's test asks whether a series has "
            "one change in its level. It turns the readings into ranks first (chapter 4). Then it tries every place "
            "to split the series in two. At each split, it asks how far the ranks before lie above or below the "
            "ranks after. This is the Mann-Whitney statistic of the split (chapter 4). The split where it is "
            "largest is the likely change point. That largest value is called U*. The test needs no bell shape, "
            "because it uses ranks. based_on=\"ranks\" runs it, as R trend does. It gives a p-value for the change, "
            "which the PELT search of the previous entry does not. The p-value is an approximation, good when it is "
            "below 0.5. At 0.5 or more, read it only as a rough guide; simplydata never prints more than 1. The "
            "test finds one change only. With two changes, it may find one of them, or neither. Ties weaken the "
            "ranks. So the printout adds a note when more than half the readings share their value with another, "
            "a cut-off simplydata chose. The test also assumes that no reading is linked to the ones before it. "
            "sorted_by= names the time column, and the readings are taken in its order. No reading may be empty."
        ),
        use_when=(
            "You expect at most one change in the level of a series, at a time you do not know.",
            "You want a p-value for that change.",
            "The readings may be lopsided or have far-out values, so ranks suit them.",
        ),
        not_when=(
            "There may be several changes. Leave out based_on= for the PELT search (previous entry, this chapter).",
            "You know the date of the change. Use table.fit_line with changes_at= (next entry, this chapter).",
            "The level drifts slowly, not in a jump. Use table.find_trend_of (this chapter).",
            "The readings are strongly linked to the ones before, even within the stretches before and after the "
            "change. Check each stretch with table.find_autocorrelation_of (this chapter): a jump alone makes the "
            "whole series look linked. If they are linked, read a change found only as a hint.",
        ),
        code=("case:table.find_change_points_in|the Nile, as the book reads it from R: Pettitt's test, the PELT "
              "search and the autocorrelation of each piece",),
        reading=(
            "The code reads the yearly flow of the Nile at Aswan from R, 1871 to 1970, in 100 million cubic "
            "metres (100 readings). Pettitt's test finds the most likely change after 1898. The "
            "average flow is 1098 up to 1898, and 850 from 1899 on. U* is 1617. If the level truly never changed, a "
            "split this clear or clearer would turn up in fewer than 1 study in 10,000. Far below 0.5, this "
            "approximate p-value is good. Cobb (1978) studied the same drop; a test alone cannot show its cause. "
            "PELT (previous entry) also finds one change, after 1898. As its Method line says, it first scales the "
            "flows by a noise size from neighbour differences. Then the code "
            "checks each piece for links between years. Up to 1898, the link with the year before is 0.120, inside "
            "the noise band of 0.370. From 1899, it is 0.178, inside 0.231. With 28 readings, the first check "
            "catches only strong links. In the later piece, the link 4 years back, -0.304, lies outside its band, "
            "and a Ljung-Box test gives p = 0.038. So the year before shows no clear link, but a "
            "weaker pattern may be there. The last line repeats five numbers in full. In a report, write: \"Pettitt's test "
            "found one change in the Nile's yearly flow, after 1898 (U* = 1617, p < 0.0001). The mean flow fell "
            "from 1098 to 850 (100 million cubic metres).\""
        ),
        references=("pettitt1979", "cobb1978"),
        terms=("Pettitt's test",),
        further=(
            "Picture the yearly rainfall of a town, written on cards in year order. Each card also gets a rank: 1 "
            "for the driest year, 2 for the next, and so on up.",
            "Now cut the pile of cards in two. Say the early years were wetter. Then the early cards hold mostly "
            "high ranks, and the later cards mostly low ones.",
            "Try every place to cut. The cut where the two piles differ most is the best guess for the change.",
            "Then ask how often pure chance would give a cut this clear or clearer. That is the p-value. Only the ranks are "
            "used, so one very wet year cannot pull the answer far.",
            "The test looks for one cut only. A series with two changes needs a search, such as PELT.",
        ),
    ),
    Entry(
        keys=("table.fit_line changes_at=", "table.explain changes_at="),
        checklist=("AA16",),
        title="Did a known event change the level or the trend: interrupted time series",
        question="A treatment works opened on 1 April 2025. How much did the nitrate in the river change after it?",
        idea=(
            "Say you know the date of an event, such as a new law or a new treatment works. An interrupted time "
            "series asks what changed at that date. table.fit_line with changes_at= fits a line before the date. At "
            "the date the line may jump: the level change. After it the line may be steeper or flatter: the slope "
            "change. This is segmented regression: a line in two pieces that meet at the date, with a jump allowed "
            "there. table.explain with changes_at= fits the same model and allows more columns. It also works for "
            "counts with outcome=\"counts\". The design needs enough readings before and after the event. It also "
            "needs nothing else to change at the same date. A comparison series without the event helps to rule that "
            "out. The readings are in time order, so neighbouring leftovers may be alike. Then the intervals are too "
            "narrow. simplydata prints the correlation of each leftover with the one before. It does not correct for "
            "it. Dates count as days since the first date."
        ),
        use_when=(
            "You know the date of an event and want the jump and the change of slope at it.",
            "You have many readings before and after the event.",
            "You have a comparison series without the event, or good reason to think nothing else changed.",
        ),
        not_when=(
            "You do not know when the change happened. Use table.find_change_points_in (this chapter).",
            "The leftovers are strongly linked in time. Use table.explain with robust_errors=\"in time order\" "
            "(chapter 8).",
            "There are only a few readings on one side of the event. The slope there is then guesswork. Compare "
            "the averages with table.compare_averages_of instead (chapter 4).",
        ),
        code=("underneath:table.fit_line changes_at=", "underneath:table.explain changes_at="),
        reading=(
            "The code keeps Station B, with 722 readings, nearly one a day. Before 2025-04-01 the nitrate rose by "
            "0.000406 a day (95 % CI 0.000168 to 0.000643). At that date the level changed by -1.57 mg/L (95 % CI "
            "-1.67 to -1.47). Say there were truly no jump. Then a jump this big or bigger would turn up in fewer than 1 study "
            "in 10,000 (p < 0.0001). The slope changed by -0.000248 a day, with an interval from -0.000812 to "
            "0.000317. A change this big or bigger would turn up in about 39 of 100 studies if the slope truly stayed the same "
            "(p = 0.389). So the data cannot tell whether the slope changed. The model used 453 readings before and "
            "269 after. The correlation of each leftover with the one before is 0.01, near 0, as the intervals "
            "assume. The second part gives the same jump by explain. Fitting the same model to Station A, without "
            "the works, would make a useful comparison series. In a report, write it like this. \"When the works "
            "opened, nitrate changed by -1.57 mg/L (95 % CI -1.67 to -1.47).\""
        ),
        references=("bernal2017",),
        terms=("interrupted time series", "level change", "slope change", "comparison series"),
        further=(
            "A town puts in speed bumps on 1 March. Did accidents go down? Looking at the month after is not "
            "enough. Accidents might have been falling anyway.",
            "An interrupted time series looks at the whole run of months. It draws the trend before the bumps. Then "
            "it asks whether the line jumped, or bent, on 1 March.",
            "This is stronger than a before-and-after look. It still has a weak spot. Something else might have "
            "changed on the same day, such as a new police patrol.",
            "A second town without speed bumps helps. If its line did not jump, the bumps look more likely to be "
            "the cause.",
        ),
    ),
    # ---------------------------------------------------------------- forecasts and how good they are
    Entry(
        keys=("table.forecast", "nums.forecast"),
        checklist=("AA12", "AA13"),
        title="What comes next: forecasts by Holt-Winters exponential smoothing, with prediction intervals",
        question="How many visitors will each museum have in each month of next year, and how sure is that?",
        idea=(
            "table.forecast gives the next values of a column, each with a prediction interval. The default is "
            "Holt-Winters exponential smoothing. It keeps three running estimates: the level, the trend and the "
            "season. After each new reading it nudges each estimate towards what it just saw. Three smoothing "
            "weights, from 0 to 1, say how hard it nudges. A weight near 0 means the estimate hardly moves. The "
            "forecast carries the last level and trend on, and adds the season. repeats_every=\"year\" gives the "
            "season. steps_ahead= says how far to forecast. Other test_method= values give simpler forecasts, such "
            "as \"last value\" and \"same season last time\". The intervals widen the further ahead you go. They "
            "assume that the future behaves like the past. They also take the model as known. So real forecasts "
            "often miss their intervals more than 5 times in 100. A damped trend flattens out further ahead, and "
            "such trends often forecast better. simplydata gives them only through trend=\"automatic\", where R may "
            "choose one. nums.forecast does the same for a list of numbers."
        ),
        use_when=(
            "You want forecasts of a series, with an interval for each step.",
            "The series has a level, maybe a trend, and maybe a season that repeats.",
            "You have several full cycles of readings, evenly spaced.",
        ),
        not_when=(
            "You want R to choose the form of exponential smoothing. Use trend=\"automatic\", "
            "season=\"automatic\" (this chapter).",
            "You want to know which method would have forecast best. Use table.compare_forecasts_for (this "
            "chapter).",
            "You want the forecast drawn after the data. Use chart.draw_forecast (this chapter).",
            "Other columns are known to drive the series. Use using= with test_method=\"arima\" (this chapter).",
        ),
        code=("help:table.forecast", "help:nums.forecast"),
        reading=(
            "Each museum gets its own forecast for the 12 months of 2026. For Harbour Museum the weights are 0.0579 "
            "on the level, 0.0266 on the trend and 0.285 on the season. So the level and trend move slowly. January "
            "2026 is forecast at 2016 visitors, with a 95 % prediction interval from 1887 to 2146. December is "
            "forecast at 2109 (1976 to 2241). The intervals widen only a little over the year, because the small "
            "weights let the level and trend move little. The leftover one-step errors show no clear pattern "
            "(Ljung-Box, p = 0.282). Say there were truly no pattern. Then this much would turn up in about 28 of "
            "100 studies. So the data cannot tell. That is no proof that the model is right. The printout names 24 "
            "degrees of freedom, none taken off for the fitted weights. Hill Gallery is forecast at 947 for January. "
            "The second part uses the numbers word on the first 144 values. Those are Harbour Museum, so the numbers "
            "are the same. In a report, write it like this. \"Holt-Winters forecast 2016 visitors to Harbour Museum "
            "for January 2026 (95 % prediction interval 1887 to 2146).\""
        ),
        references=("winters1960", "fpp3", "chatfield1993", "gardner1985"),
        terms=("forecast", "Holt-Winters exponential smoothing", "smoothing weight", "damped trend"),
        further=(
            "A weather forecaster does not guess from nothing. She starts from today's weather, the way it has "
            "been changing, and what is normal for the time of year.",
            "Holt-Winters works the same way. It keeps three running guesses: the current level, the current "
            "trend and the usual pattern for each month. Each new reading updates them a little.",
            "The forecast simply carries these guesses forward. The interval says how far off it might be.",
            "Two warnings. The further ahead, the less sure. And the interval assumes the future is like the past. "
            "A shock, such as a closure, is not in it.",
        ),
    ),
    Entry(
        keys=('table.forecast order="automatic"',),
        checklist=("AA11",),
        title="Letting R choose the model: ARIMA and seasonal ARIMA by auto.arima",
        question="Which ARIMA model suits my monthly visitors, and what does it forecast?",
        idea=(
            "An ARIMA model forecasts a reading from three things. Past values are readings some rows back. "
            "Differences are changes from the reading before, which turn a wandering series steady. Past errors are "
            "how far earlier one-step forecasts were off. order=(p, d, q) gives the number of each. A seasonal ARIMA "
            "adds the same three, 12 rows back, for a yearly season. Choosing these numbers by hand needs skill. "
            "order=\"automatic\" lets R's auto.arima choose them. It picks the differences by a test first. Then it "
            "tries every order of past values and past errors up to its limits. It keeps the one with the smallest "
            "AICc (chapter 9). That choice is only among the models it tried. It says nothing about models it did "
            "not try. Nor does a small AICc prove a good forecast. The chosen order comes from the same data, so the "
            "intervals are a little too narrow. The printout names the order chosen, and checks the leftover errors "
            "with the Ljung-Box test."
        ),
        use_when=(
            "You want a forecast from an ARIMA model, without choosing its order by hand.",
            "The series has a season, and you give repeats_every= so that seasonal orders are tried too.",
            "You want the same answer as R's auto.arima.",
        ),
        not_when=(
            "You know the order you want. Give order=(p, d, q) and seasonal_order= (this chapter).",
            "You want to know whether ARIMA beats simpler forecasts. Use table.compare_forecasts_for with "
            "order=\"automatic\" (this chapter).",
            "The series is short, say a few cycles. Many orders then fit about equally well. Use exponential "
            "smoothing, the default of table.forecast (this chapter).",
        ),
        code=('underneath:table.forecast order="automatic"',),
        reading=(
            "For Harbour Museum, auto.arima chose ARIMA(0,0,0)(2,1,0)[12] with drift. In words: no past values or "
            "errors of the month before. For the season, it takes the change from the same month last year, and the "
            "values 12 and 24 months back. The drift, 6.94, is the rise per month. January 2026 is forecast at 1997 "
            "(95 % prediction interval 1868 to 2126). But the leftover errors still hold a pattern (Ljung-Box, p = "
            "0.0006). Say there were truly no pattern. Then this much would turn up in fewer than 1 study in 1000. "
            "The Holt-Winters leftovers showed no clear pattern; this model leaves one. For Hill Gallery, auto.arima "
            "chose ARIMA(0,0,0)(0,1,1)[12] with drift. Its leftovers show no clear pattern (p = 0.316). Each "
            "printout warns that the intervals are a little too narrow. The last note suggests the log of the "
            "column, for swings that grow with the level. In a report, write it like this. \"Auto.arima chose "
            "ARIMA(0,0,0)(0,1,1)[12] with drift for Hill Gallery (smallest AICc).\""
        ),
        references=("hyndman2008auto", "fpp3", "ljung1978"),
        terms=("ARIMA model", "seasonal ARIMA", "drift"),
        further=(
            "An ARIMA model is a recipe for the next reading. It mixes recent readings, recent changes and recent "
            "surprises.",
            "Say sales were high last month and the forecast was too low. A model with a past error may raise next "
            "month's forecast a little.",
            "There are many possible recipes. The computer tries a lot of them and keeps the one that fits best, "
            "with a fine for being complicated.",
            "That is a contest among the recipes it tried. A recipe it never tried might be better. And the winner "
            "of a contest on old data still has to prove itself on new data.",
        ),
    ),
    Entry(
        keys=('table.forecast trend="automatic", season="automatic"',
              'table.forecast test_method="season removed first"'),
        checklist=(),
        title="Letting R choose the form of exponential smoothing: ETS and STL forecasts",
        question="Should my exponential smoothing have a damped trend, or a season that grows? Can R choose?",
        idea=(
            "Exponential smoothing comes in many forms. Errors can be added or multiplied. The trend can be missing, "
            "added or damped. A damped trend flattens out further ahead. The season can be missing, added or "
            "multiplied. A multiplied season grows with the level. ETS stands for error, trend and season. Each form "
            "has a three-letter name, such as ETS(A,A,A): added errors, an added trend and an added season. "
            "trend=\"automatic\" and season=\"automatic\" let R's ets choose the form with the smallest AICc. As "
            "with ARIMA, the choice is among the forms tried, and the intervals come out a little too narrow. "
            "test_method=\"season removed first\" takes another road. It takes the season out by STL, forecasts what "
            "is left, and puts the season back. ets chooses the form of the middle step. Both need repeats_every= "
            "for a season. Both run in R's forecast package."
        ),
        use_when=(
            "You want exponential smoothing, and are unsure which trend or season form fits.",
            "The season may grow with the level, or the trend may flatten out.",
            "The season changes slowly over the years, with test_method=\"season removed first\".",
        ),
        not_when=(
            "You want a classic Holt-Winters forecast with fixed choices. Use table.forecast without these options "
            "(this chapter).",
            "You want an ARIMA model. Use order=\"automatic\" (this chapter).",
            "You want to know which method would have done best. Use table.compare_forecasts_for (this chapter).",
        ),
        code=('underneath:table.forecast trend="automatic", season="automatic"',
              'underneath:table.forecast test_method="season removed first"'),
        reading=(
            "Both parts forecast Harbour Museum 6 months ahead. In the first, ets chose ETS(A,A,A). The weights are "
            "tiny: 0.00252 on the level, 0.00251 on the trend and 0.000126 on the season. So the model treats the "
            "trend and season as almost fixed. ets measures these weights on another scale than Holt-Winters, so do "
            "not compare them directly. January 2026 is forecast at 1988 (95 % prediction interval 1876 to 2101). "
            "The leftover errors still hold a pattern (Ljung-Box, p = 0.0003). That test uses 8 degrees of freedom: "
            "it takes off the 16 values ets fitted. Holt-Winters took none off, so the two p-values are not on one "
            "footing. In the second part, STL took the season out first. Then ets chose ETS(M,A,N) for the rest: "
            "multiplied errors, an added trend and no season. January is forecast at 2015 (1895 to 2135). Its "
            "leftovers also hold a pattern (p < 0.0001). Both printouts warn that the form was chosen from the data. "
            "To see which method forecasts better, check them on held-back readings with table.compare_forecasts_for "
            "(this chapter). In a report, write it like this. \"Exponential smoothing with the form chosen by ets, "
            "ETS(A,A,A), forecast 1988 visitors for January 2026.\""
        ),
        references=("hyndman2002", "hyndman2008", "fpp3", "cleveland1990"),
        terms=("ETS form",),
        further=(
            "Some shops grow by the same number of customers each year. Others grow by the same share. The first is "
            "an added trend, the second more like a multiplied one, which ets does not try here.",
            "Seasons differ in the same way. A summer peak of 200 extra visitors every year is added. A summer peak "
            "that is always a third above normal is multiplied, and grows as the museum grows.",
            "A damped trend slows down the further you look ahead. Many real trends do. That often makes damped "
            "forecasts safer.",
            "Letting the computer choose saves guesswork. But its choice is still a guess, and the intervals do not "
            "show that.",
        ),
    ),
    Entry(
        keys=("draw_forecast",),
        checklist=(),
        title="Drawing the forecast after the data: a forecast chart with its prediction band",
        question="How do I show the forecast as a dashed line after the data, with its interval as a band?",
        idea=(
            "chart.draw_forecast continues a line chart into the future. It takes x= and y= from the lines drawn "
            "before it. Each colour group of the lines is forecast on its own. The forecast is a dashed line. Its "
            "prediction interval is a shaded band. The numbers and the printed sentences are those of "
            "table.forecast, with the same options. So test_method=, repeats_every=, steps_ahead= and interval= all "
            "work here. A chart shows at once whether the forecast carries on the pattern of the data. It also shows "
            "how the band compares with the ups and downs of the past. A band that looks narrower than the past "
            "swings is a warning. Remember that the band assumes the model is right. It leaves out the chance that "
            "the future breaks the pattern. It also leaves out the chance that another model would fit as well and "
            "forecast something else. So show the chart with the method named, and keep the check on held-back "
            "readings (next entry) beside it."
        ),
        use_when=(
            "You want to show a forecast and its interval next to the data.",
            "You compare the forecasts of several groups by eye.",
            "You check whether the forecast carries on the pattern of the past.",
        ),
        not_when=(
            "You want the forecast numbers in a table. Use table.forecast (this chapter).",
            "You want to know how good the method would have been. Use table.compare_forecasts_for (this "
            "chapter).",
            "The chart has no lines yet. Draw them first with chart.draw_lines, as the example does (this "
            "chapter).",
        ),
        code=("help:draw_forecast",),
        reading=(
            "The chart draws the visitors of both museums from 2014 to 2025, one colour each. After the data come "
            "dashed lines for the 12 months of 2026, with shaded bands. The printed lines are those of the forecast "
            "entry. Harbour Museum is forecast at 2016 visitors in January, with a 95 % prediction interval from "
            "1887 to 2146. Hill Gallery is forecast at 947 (887 to 1008). On the chart, both forecasts carry on the "
            "summer peaks and the slow rise. They do not widen much over the year. A band that looked much narrower "
            "than the past swings would be a warning, as the idea says. Year-to-year surprises, such as a closed "
            "gallery, would fall outside them. In a report, write it like this. \"Figure 1 shows the monthly "
            "visitors and the Holt-Winters forecasts for 2026 with 95 % prediction intervals.\""
        ),
        references=("fpp3", "chatfield1993"),
        terms=(),
        further=(
            "A forecast is easier to judge in a picture than in a table. You see the past and the future side by "
            "side.",
            "Does the forecast keep the rhythm of the past? Does it start where the data end? Does the band look "
            "too thin next to the past ups and downs?",
            "If the forecast looks odd, it probably is. A picture catches mistakes that a table hides.",
            "A good habit is to show the last few years of data with the forecast. Too little past hides the "
            "rhythm. Too much past makes the forecast a thin sliver at the edge.",
        ),
    ),
    Entry(
        keys=("table.compare_forecasts_for", "table.compare_forecasts_for two methods"),
        checklist=(),
        title="Which forecast method works best: checking on held-back readings, MASE and the Diebold-Mariano "
              "test",
        question="Would exponential smoothing have forecast last year better than simply repeating the year before?",
        idea=(
            "A model that fits the past well can still forecast badly. The fair check is to hide the last readings. "
            "table.compare_forecasts_for fits each method on all but the last 12 readings. Then it forecasts those "
            "12 and compares them with what happened. The readings stay in time order. Shuffled cross-validation, as "
            "in chapter 9, would let a method peek at the future. The methods are ranked by MASE, the mean absolute "
            "scaled error. It divides the average error by the average one-step error of a simple forecast within "
            "the fitted readings. So below 1 means smaller errors than that yardstick. It does not mean the method "
            "beat the simple forecast on the held-back readings. MAE, the mean absolute error, is the average size "
            "of the errors. RMSE, the root mean squared error, weighs large errors more. MAPE gives them in percent, "
            "and breaks down when readings are near 0. With exactly two methods, the Diebold-Mariano test asks "
            "whether their errors really differ. The 12 errors come from one forecast, so they are linked. The test "
            "treats them as one-step errors, so its p-value comes out too small. One held-back year is one test. "
            "Another year could rank the methods differently."
        ),
        use_when=(
            "You want to choose a forecast method by how it does on readings it has not seen.",
            "You want a simple forecast as a yardstick, so that you know whether the model helps.",
            "You compare two methods and want a test of the gap, with exactly two in test_method=.",
        ),
        not_when=(
            "You want the forecast itself. Use table.forecast with the method that won (this chapter).",
            "The rows are not in time order, such as patients. Use table.compare_models with "
            "check_on_left_out_rows=True (chapter 9).",
            "The series is short, so 12 held-back readings leave too few to fit. Give a smaller check_on_last= (this "
            "chapter).",
        ),
        code=("help:table.compare_forecasts_for", "underneath:table.compare_forecasts_for two methods"),
        reading=(
            "For Harbour Museum, exponential smoothing did best on the last 12 months, with a MASE of 0.693. So its "
            "errors were about 70 % of the one-step errors of repeating the same month last year, within the fitted "
            "years. Then come the same season last time (1.38), straight on (3.27) and last value (3.73). Straight "
            "on draws a line from the first to the last reading and carries it on. The same season last time scores "
            "above 1, since visitors changed more in this last year (128 a month on average) than in a usual year "
            "(93). For Hill Gallery the order is the "
            "same, with exponential smoothing at 0.515. The second part asks the entry's question for Harbour Museum "
            "alone. The Diebold-Mariano test compares exponential smoothing with the same season last time: DM = "
            "-3.29. Say the two methods truly erred equally. Then a gap this big or bigger would turn up in about 7 of 1000 "
            "studies (p = 0.007). But the 12 errors are linked, so this p-value is too small, as the printout warns. "
            "Read it as a rough guide. The code keeps that row. In a report, write it like this. \"On the 12 "
            "held-back months, exponential smoothing had the smallest MASE (0.693).\""
        ),
        references=("hyndman2006", "diebold1995", "harvey1997", "fpp3"),
        terms=("held-back readings", "MASE", "Diebold-Mariano test"),
        further=(
            "A student who has seen the exam questions will score well. That says nothing about what she knows.",
            "A forecast method checked on the data it was fitted to is like that student. It has seen the answers.",
            "So hide the last stretch of data. Fit the method on the rest. Then see how close it gets to what really "
            "happened.",
            "Keep the time order. The hidden stretch must come after the data the method saw. Otherwise it peeks at "
            "the future, and looks better than it is.",
        ),
    ),
    # ---------------------------------------------------------------- two series together
    Entry(
        keys=("table.forecast a list of columns", 'table.forecast show="what helps predict"'),
        checklist=("AA17",),
        title="Forecasting two series together, and does one help predict the other: VAR and Granger tests",
        question="Two sensors move together. Can I forecast both at once, and does the past of one help predict the "
                 "other?",
        idea=(
            "Give table.forecast a list of columns, and it forecasts them together. It fits a vector "
            "autoregression, or VAR. Each column is explained by its own past and the past of the others. "
            "rows_back= says how many rows back. Each forecast comes with a 95 % prediction interval. "
            "show=\"what helps predict\" gives Granger tests instead. A Granger test asks one question. Does the "
            "past of one column improve the forecasts of another, beyond that column's own past? Helping to "
            "predict is not causing. A third thing can drive both columns at different speeds. Then the "
            "earlier one helps predict the later one, though neither causes the other. VAR and these tests assume "
            "steady series. Columns that wander can give false links. Check them first, and take changes if "
            "needed. Both run in statsmodels."
        ),
        use_when=(
            "Two or more steady series are measured at the same evenly spaced times.",
            "You want forecasts of all of them that use each other's past.",
            "You want to know whether the past of one column helps predict another.",
        ),
        not_when=(
            "The columns wander. Check with table.check_steady_over_time and take changes first (this chapter).",
            "You want to explain one column from another, with effects you can read. Use table.explain with "
            "sorted_by= and rows_back= (next entry, this chapter).",
            "You want to know whether one causes the other. No time-series test shows that. Read about "
            "table.compare_balanced_groups_of and causes in chapter 20.",
        ),
        code=('underneath:table.forecast a list of columns', 'underneath:table.forecast show="what helps predict"'),
        reading=(
            "The first part forecasts the two sensor columns 4 steps ahead by VAR(2). The next signal is forecast at "
            "-0.0295, with a 95 % prediction interval from -1.06 to 0.999. The next vibration is 0.160 (-0.358 to "
            "0.678). The intervals are wide next to the forecasts. So these forecasts are rough guides at best. A "
            "larger rows_back= uses more rows back. The second part asks the Granger question, 3 rows back. The past "
            "of signal helps predict vibration (p < 0.0001). Say it truly did not help. Then a gain this big or bigger would "
            "turn up in fewer than 1 study in 10,000. But the past of vibration also helps predict signal (p < "
            "0.0001). The vibration was made as a later copy of the signal. It cannot cause the signal. It helps "
            "only because it carries the signal's own past. Vibration follows signal by 6 rows (entry 10). So "
            "vibration 1 to 3 rows back carries the signal 7 to 9 rows back. The test's own 3 rows of signal leave "
            "those out. That is the warning in the last line. In a report, write it like this. \"Each sensor's past "
            "improved the forecasts of the other (Granger F tests, p < 0.0001).\""
        ),
        references=("granger1969", "lutkepohl2005"),
        terms=("vector autoregression", "Granger test"),
        further=(
            "Ice-cream sales and sunburn cases rise and fall together. Knowing yesterday's ice-cream sales may help "
            "you guess today's sunburn cases.",
            "That is all a Granger test asks: does one series help guess another? Here it would say yes.",
            "But ice cream does not cause sunburn. Sunny weather drives both. The test cannot tell a cause from a "
            "shared driver.",
            "So read a Granger test as a statement about forecasting. It is useful for that. It is not a statement "
            "about cause.",
        ),
    ),
    Entry(
        keys=("table.explain sorted_by=, rows_back=", "table.forecast using="),
        checklist=(),
        title="Explaining or forecasting one series from another: ARDL models and ARIMA with an outside column",
        question="Oxygen in a fjord seems to follow the water temperature. How do I explain or forecast oxygen from "
                 "temperature?",
        idea=(
            "Say a logger reads oxygen and temperature every 10 minutes. Oxygen this time may depend on oxygen just "
            "before, and on temperature now and just before. table.explain with sorted_by= and rows_back= fits such "
            "a model. It is an autoregressive distributed lag model, or ARDL. rows_back=2 uses 2 rows back of both "
            "columns. Each effect is named as statsmodels names it: temperature.L1 is temperature 1 row back. "
            "rows_back=\"automatic\" lets AIC choose, among the orders up to a limit. If it chooses the limit "
            "itself, the printout says so. table.forecast with using= forecasts a column by ARIMA, with other "
            "columns as outside columns. The forecast then needs the future values of those columns. With "
            "check_on_last=, the last rows are held back to check the forecast. Their true outside values are used. "
            "That is fair only if those values would be known in advance. Wandering columns can show links that are "
            "not there. Check steadiness first, or use differences."
        ),
        use_when=(
            "You want one series explained by its own past and another series now and before.",
            "You want a forecast that uses an outside column you will know in advance.",
            "The columns are steady, or wander together, as the next entry checks.",
        ),
        not_when=(
            "The rows are not a time series. Use table.explain without sorted_by= (chapter 8).",
            "You want both columns forecast together. Use table.forecast with a list of columns (this chapter).",
            "You will not know the outside column in advance. A forecast that needs it is then of no use. Use "
            "table.forecast on the column alone (this chapter).",
        ),
        code=('underneath:table.explain sorted_by=, rows_back=', 'underneath:table.forecast using='),
        reading=(
            "The first part explains oxygen from its own last 2 rows, and temperature now and in each of its last 2 "
            "rows. It used 430 rows, since the first 2 have no rows before them. The table it gives back holds one "
            "row per effect. The next entry turns them into one long-run effect. The second part forecasts oxygen by "
            "ARIMA(1,1,0) alone, and holds back the last 12 readings to check. ar1, the weight on the change one row "
            "back, is -0.464. The forecast was off by 0.0444 on average. The third part adds temperature as an "
            "outside column. Its effect is -0.183: in these data, warmer water goes with less oxygen. Now the "
            "forecast was off by 0.0353 on average. So temperature helped here. But this check used the true "
            "temperatures of the held-back rows. A real forecast would not know them in advance, so the check is too "
            "kind. The MASE of 0.745 says these errors were about three quarters of the one-step errors of the last "
            "value within the fitted readings. In a report, write it like this. \"ARIMA(1,1,0) with the true "
            "temperatures forecast oxygen with an MAE of 0.0353 on 12 held-back readings (MASE 0.745).\""
        ),
        references=("pesaran1999", "durbin2012", "fpp3"),
        terms=("autoregressive distributed lag model", "outside column"),
        further=(
            "Picture a room heated by a radiator. The room's warmth now depends on its warmth a minute ago, and on "
            "how hot the radiator was then and is now.",
            "A model of this kind uses both pasts at once. Its own past carries the slow change. The other series "
            "carries the push from outside.",
            "For forecasting there is a catch. To use the radiator in tomorrow's forecast, you must know tomorrow's "
            "radiator setting. If you do not, the outside column cannot help.",
        ),
    ),
    Entry(
        keys=("table.check_steady_over_time a list of columns", 'table.explain show="long run"'),
        checklist=(),
        title="Two series that wander together: the Engle-Granger test and the long-run effect",
        question="Oxygen and temperature both wander. Do they wander together, held by a link that lasts?",
        idea=(
            "Two series can each wander, yet stay close to each other. A dog and its owner both roam the park, but "
            "the lead keeps them together, in Murray's picture. Such series are cointegrated: in this book, they "
            "wander together. Give table.check_steady_over_time a list of columns, and it runs the Engle-Granger "
            "test. It fits the first column on the others. Then it asks whether the gap between them wanders. The "
            "test starts from the claim that they wander apart. A small p-value says they wander together. Each "
            "column should wander on its own. Check each one first. table.explain with show=\"long run\" gives the "
            "long-run effect from an ARDL model. It says how far one column moves for each 1 of the other, once "
            "things settle. The bounds test asks whether a long-run link exists. It gives two p-values: one if every "
            "column is steady, one if every column wanders. Both must be small."
        ),
        use_when=(
            "Two or more columns each wander, and you think a link holds them together.",
            "You want the size of the long-run link, with show=\"long run\".",
            "You need to know whether to model the levels or only the changes.",
        ),
        not_when=(
            "The columns are steady on their own. The Engle-Granger test then means nothing, though the bounds test "
            "still works. Ask about their link with table.forecast and show=\"what helps predict\" (this chapter).",
            "You have not checked each column alone. Run table.check_steady_over_time on each first (this chapter).",
            "You want a forecast of all the columns that keeps their link. Use table.forecast with "
            "wander_together=True (this chapter).",
        ),
        code=('underneath:table.check_steady_over_time a list of columns', 'underneath:table.explain show="long run"'),
        reading=(
            "The first two checks look at each column alone. Oxygen wanders: ADF gives p = 0.785 and KPSS p below "
            "0.01, so both tests agree. Temperature wanders too (ADF p = 0.686, KPSS p below 0.01). The practice "
            "table was made that way: a slowly wandering water mass moves both. Then the Engle-Granger test asks "
            "whether they wander together. It points that way. Say they truly wandered apart. Then a gap this steady "
            "would turn up in fewer than 1 study in 10,000 (p < 0.0001). The Method line repeats the warning: each "
            "column should wander on its own. The second part gives the long-run link from the ARDL model of the "
            "previous entry, with 2 rows back. In the long run, oxygen moves by -0.448 mg/L for each 1 °C of "
            "temperature. In these data, warmer water goes with less oxygen; that alone does not show a cause. The "
            "bounds test gives F = 90.3. Both of its p-values are below 0.0001. With no long-run link, an F this "
            "large or larger would turn up in fewer than 1 study in 10,000. So the data point to a long-run link whether the "
            "columns are steady or wander. In a report, write it like this. \"Oxygen and temperature wandered "
            "together (Engle-Granger, p < 0.0001). In the long run, oxygen was 0.448 mg/L lower for each 1 °C "
            "warmer.\""
        ),
        references=("engle1987", "pesaran2001", "mackinnon1994", "murray1994"),
        terms=("wander together", "Engle-Granger test", "long-run effect", "bounds test"),
        further=(
            "Picture two drunk friends walking home arm in arm. Each one staggers about. You cannot say where "
            "either will be in ten minutes.",
            "But they will be close to each other. Their arms hold them together. The gap between them stays "
            "small, even though each one wanders.",
            "Two series can behave like that. Prices of the same goods in two towns may each drift, but they "
            "cannot drift far apart for long.",
            "A test of wandering together asks whether the gap between them stays steady. If it does, the link "
            "between the two lasts.",
        ),
    ),
]
