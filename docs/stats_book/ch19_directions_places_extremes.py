"""Chapter 19 of "Statistics with simplydata": directions, places and extremes.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- directions
    Entry(
        keys=("table.find_average_direction_of", 'table.find_summary_of show="circular average"'),
        checklist=("AC01", "AC05"),
        title="The average of directions: circular mean, resultant length and rose diagram",
        question="My currents flow to 350° and 10° and so on. What is their average direction, and how close "
                 "together are they?",
        idea=(
            "Say one current flows to 350° and another to 10°. Both point a little off north. The plain average "
            "of 350 and 10 is 180, which points south. That is plainly wrong. A compass goes round, so 360 is the "
            "same as 0. Values like these are circular data. Times of day are circular too: 23:00 and 01:00 lie "
            "two hours apart. So are months of the year. table.find_average_direction_of turns each direction "
            "into an arrow of length 1. It adds the arrows up and takes their average. The way that average arrow "
            "points is the average direction, or circular mean. Its length is the resultant length. It runs from "
            "0 to 1. Near 1, the directions point nearly the same way. Near 0, they have no clear average "
            "direction. full_turn= gives the size of a full turn: 360 for degrees, 24 for hours, 12 for months. "
            "It has no default. Radians are a unit for angles in which a full turn is about 6.28. Degrees read "
            "as radians would give a wrong answer without any warning. "
            "table.find_summary_of with show=[\"circular average in degrees\"] puts the same mean into a summary "
            "table. A rose diagram, drawn by chart.draw_wind_rose, shows how many directions fall in each slice "
            "of the compass."
        ),
        use_when=(
            "The values are angles, compass bearings, times of day, days of the year or months.",
            "You want the average direction and how close together the directions are.",
            "You can say how big a full turn is: 360 degrees, 24 hours or 12 months.",
        ),
        not_when=(
            "The values lie on a line with two ends, such as depths or marks. Use table.find_average_of "
            "(chapter 1).",
            "The resultant length is near 0. Then the average direction means little. Look at the rose diagram "
            "with chart.draw_wind_rose (this chapter), and test with table.compare_shape_to and "
            "shape=\"even around the circle\" (this chapter).",
            "You want to compare the directions of two groups. simplydata cannot test that yet; for_each_group_in= "
            "only describes each group (this chapter).",
        ),
        code=("help:table.find_average_direction_of", "steps:draw_wind_rose"),
        reading=(
            "The table holds 60 made-up stations in a fjord. Each has the direction in which its current mostly "
            "flows. The first line gives the average direction: 354°, a little west of north. A plain average "
            "would be far off, since many directions lie just below 360 and many just above 0. The resultant "
            "length is 0.93. So the directions lie close together. The circular standard deviation is 22°. It "
            "says how widely the directions spread around the average, in degrees. The next lines name the "
            "method. They also say that R circular gives the same direction from -180 to 180: it would print -6° "
            "for 354°. The rose diagram "
            "shows one clump of bars round north and almost nothing elsewhere. That fits the high resultant "
            "length. In a report, write it like this. \"The average current direction was 354° (resultant "
            "length 0.93, circular standard deviation 22°, 60 stations).\""
        ),
        references=("fisher1993", "mardia1999"),
        terms=("circular data", "average direction", "resultant length", "circular standard deviation",
               "rose diagram"),
        further=(
            "Some values go round in a circle. After 359 degrees comes 0 again. After 23:59 comes midnight. After "
            "December comes January.",
            "For such values, the plain average can be badly wrong. Two winds from just west and just east of "
            "north have a plain average that points south.",
            "The fix is to think of each value as a short arrow. Lay all the arrows end to end. The line from the "
            "start to the end points in the average direction.",
            "If the arrows all point the same way, that line is long. If they point every way, they cancel out, "
            "and the line is short. Divide its length by the number of arrows. That is the resultant length, from 0 "
            "to 1.",
            "A short line has two possible stories. The values may be spread all round the circle. Or they may "
            "form two clumps on opposite sides. The numbers cannot tell these apart, so always draw the rose "
            "diagram too.",
        ),
    ),
    Entry(
        keys=('table.compare_shape_to shape="even around the circle"',),
        checklist=("AC02", "AC04"),
        title="Do the directions have a preferred way: the Rayleigh test and the von Mises shape",
        question="Do my currents favour one direction, or could they point any way at all?",
        idea=(
            "Say directions were spread evenly all round the compass. Their resultant length would still not be "
            "exactly 0, because of chance. The Rayleigh test asks whether the resultant length is bigger than "
            "chance alone would give. Its starting claim is that every direction is as likely as any other. A "
            "small p-value says the directions favour one way. table.compare_shape_to with shape=\"even around the "
            "circle\" runs it, and full_turn= gives the size of a full turn. The test looks for one clump only. "
            "Directions gathered on two opposite sides cancel out, like wind that blows up and down a valley. "
            "Then the test sees no preferred way, though there clearly is a pattern. So look at the rose diagram "
            "first. The usual shape for one clump of directions is the von Mises distribution. It is the circle's "
            "cousin of the bell curve. It has an average direction and a von Mises concentration: the higher it "
            "is, the tighter the clump. sdata.distribution(\"von mises\", average=0, concentration=2) makes one, "
            "with angles in radians. Say you do not know the favoured direction beforehand. Then no test finds "
            "one clump more often than the Rayleigh test. A test told the direction in advance, such as the V "
            "test, can do better. The V test is not in simplydata yet."
        ),
        use_when=(
            "The values are directions or times of day, and you want to know whether they favour one way.",
            "The rose diagram shows at most one clump.",
            "There are at least 5 directions.",
        ),
        not_when=(
            "The rose diagram shows two clumps on opposite sides. The Rayleigh test usually misses them. Describe them with "
            "chart.draw_wind_rose (this chapter); a test for two clumps is not in simplydata yet.",
            "You want to know whether the values on a line follow a bell curve. Use table.compare_shape_to "
            "without full_turn= (chapter 3).",
            "You want to compare two groups of directions. simplydata cannot do that yet; describe each group with "
            "table.find_average_direction_of and for_each_group_in= (this chapter).",
        ),
        code=('underneath:table.compare_shape_to shape="even around the circle"',),
        reading=(
            "The first line gives the answer in words: the current directions have a preferred direction. The "
            "resultant length is 0.93, from 60 directions. The next line gives the p-value. Say the directions "
            "were spread evenly around the circle. Then directions this close together would turn up in fewer "
            "than 1 study in 10,000 (p < 0.0001). The last line names the test and the R package behind it. It "
            "also says that the units are always given to R, because R circular reads plain numbers as radians. "
            "The answer agrees with the rose diagram of the previous entry, which showed one clump round north. Had "
            "the p-value been large, the test would not have shown that the directions are even. They might form "
            "two opposite clumps, or there might be too few of them. In a report, write it like this. \"The "
            "current directions were not spread evenly (Rayleigh test, resultant length 0.93, n = 60, p < 0.0001).\""
        ),
        references=("mardia1999", "fisher1993"),
        terms=("Rayleigh test", "von Mises distribution", "von Mises concentration"),
        further=(
            "Spin a fair arrow 60 times. It stops at a new place each time. The stops are spread all round the "
            "circle, but never quite evenly.",
            "So even fair spins give a short average arrow, not a length of exactly 0. The question is whether "
            "your arrow is longer than fair spins would give.",
            "The test answers that with a p-value. A small p-value says the directions favour one way.",
            "Picture a road through a valley. Cars go both up and down it. Their directions form two clumps on "
            "opposite sides, and the arrows cancel out. The test then sees nothing, though every car follows the "
            "road. That is why the picture comes first.",
            "A clump of directions often has a hump shape round the circle. It is high at the favoured direction "
            "and low on the far side. This hump is the von Mises shape.",
        ),
    ),
    # ---------------------------------------------------------------- places
    Entry(
        keys=("table.find_autocorrelation_of x=", "table.find_autocorrelation_of nearest="),
        checklist=("AC08",),
        title="Are nearby places alike: Moran's I",
        question="Is the zinc in the mud more alike at stations close together than at stations far apart?",
        idea=(
            "Say you measure zinc in the mud at 60 stations. Stations near an old harbour may all have a lot. "
            "Stations far out may all have little. Near things tend to be alike. This is spatial "
            "autocorrelation. It matters for two reasons. First, it may be what you want to find. Second, it "
            "breaks a promise of ordinary tests. Rows from nearby places are not independent. So ordinary tests "
            "on such rows are too sure of themselves. Moran's I measures how alike nearby values are. It is near "
            "0 when the values are scattered over the places at random, and above 0 when nearby values are alike. "
            "Below 0, nearby values differ more than chance would give, like the squares of a chessboard. With no "
            "pattern it is a little below 0: -1 divided by the number of places minus 1. "
            "table.find_autocorrelation_of with x= and y= gives it. You must say which places count as neighbours, "
            "and how much. These are the spatial weights. By default every pair counts, and nearer pairs count "
            "more: the weight is 1 divided by the distance. nearest=6 counts only the 6 nearest places of each "
            "place. Different weights give a different Moran's I, so always report them. The p-value comes from "
            "shuffling the values over the places 999 times, with a fixed seed."
        ),
        use_when=(
            "Each row is a place with an x and a y, such as metres east and north on a map.",
            "You want to know whether nearby places have more alike values than places far apart.",
            "You want to check whether rows from places are independent. Check what is left after your model (its "
            "residuals), not only the raw values.",
        ),
        not_when=(
            "The places are given as longitude and latitude. Add on_globe=True (next entry, this chapter).",
            "You want to know how fast nearby places stop being alike, not just whether they are alike. Use "
            "table.find_variogram_of (this chapter).",
            "The rows are readings in time, not places. Use table.find_autocorrelation_of with sorted_by= "
            "(chapter 18).",
            "Two rows share one place. simplydata refuses this; average them first with table.find_average_of and "
            "for_each_group_in= (chapter 1).",
        ),
        code=("underneath:table.find_autocorrelation_of x=", "underneath:table.find_autocorrelation_of nearest="),
        reading=(
            "The first part uses the default weights: every pair counts, nearer pairs more. Moran's I is 0.174. "
            "With no pattern it would be about 0: -0.017 for 60 places. So nearby "
            "stations have more alike zinc than distant ones. The p-value is 0.001. That is the smallest p-value "
            "999 shuffles can give. Say the zinc values were scattered over the places at random. Then values "
            "this alike would turn up in at most about 1 study in 1,000. The second part counts only the 6 "
            "nearest stations of each station. Now Moran's I is 0.445. Same data, other weights, another answer. "
            "Both say that nearby stations are alike. But the size of Moran's I depends on the weights, so a "
            "report must name them. Choose them before you look at the answer. In a report, write it like this. "
            "\"Zinc was alike at nearby stations (Moran's I = 0.174, inverse-distance weights; permutation "
            "p = 0.001).\""
        ),
        references=("moran1950", "bivand2018", "legendre1993"),
        terms=("spatial autocorrelation", "Moran's I", "spatial weights"),
        further=(
            "Think of house prices along a street. A big house sits next to other big houses. A run-down corner "
            "has several cheap ones.",
            "So knowing one price tells you something about the next one. Places close together tend to be "
            "alike.",
            "Most tests assume that each row brings new information. Two stations side by side bring less than "
            "two stations far apart. They partly repeat each other.",
            "A test that ignores this thinks it has more information than it has. Its p-values come out too small. "
            "Moran's I is a check for this. It is also a finding in its own right.",
            "Which places count as neighbours is your choice. You might take all places, nearer ones counting "
            "more. You might take only the six nearest. The answer depends on that choice, so say it.",
        ),
    ),
    Entry(
        keys=("table.find_autocorrelation_of on_globe=",),
        checklist=("AC13",),
        title="Places on the globe: great-circle distances",
        question="My places are given as longitude and latitude. Can I treat them as x and y on a flat map?",
        idea=(
            "Say your places are given in degrees: longitude east and latitude north. Near the equator, one degree "
            "east is about 111 km. Near Bergen, at 60° north, it is only about 56 km. At the poles it is 0. So a "
            "flat distance on degrees treats a step east as longer than it is, the further you go from the "
            "equator. That error does not shrink with the area. At 60° north a step east counts double, in a "
            "small bay as in an ocean. The right distance follows the curve of the earth. It is the great-circle "
            "distance, the shortest way over the surface. on_globe=True tells table.find_autocorrelation_of that "
            "x= is longitude and y= is latitude. It then uses great-circle distances in metres for the weights. "
            "It refuses columns outside -180 to 180 and -90 to 90. Flat distances are fine when the places are "
            "in metres, such as east and north on a map. That is why the stations table also has east and north "
            "in metres. simplydata uses great-circle distances inside this word and in the regions of a later "
            "entry. It has no word yet that gives the distance between two places. Nor can it turn degrees into "
            "metres yet."
        ),
        use_when=(
            "The places are given as longitude and latitude in degrees.",
            "The area can be of any size: a bay, a sea or the whole earth.",
            "You want Moran's I with distances that follow the earth's surface.",
        ),
        not_when=(
            "The places are in metres on a map, such as east and north. Leave on_globe= out (previous entry, this "
            "chapter).",
            "You want the distance between two places as a number of its own. simplydata cannot give it yet; "
            "table.find_distances_between_rows gives flat distances only (chapter 17).",
            "You want another word of this chapter on longitude and latitude, such as table.find_variogram_of. Only "
            "this word has on_globe=, and simplydata cannot turn degrees into metres yet (this chapter).",
        ),
        code=("underneath:table.find_autocorrelation_of on_globe=",),
        reading=(
            "The code uses the longitude and latitude of the same 60 stations. Moran's I is 0.174, with weights "
            "1 / distance between all pairs. The distances are great-circle distances in metres. In the previous entry, "
            "east and north in metres also gave 0.174. Both ways measure true distances, so they agree. Distances "
            "worked out on the degrees as if they were metres would not. A step of one degree east is only about "
            "half a step of one degree north at 60°. Such distances would stretch the map from east to west, and "
            "give a Moran's I of 0.199. That happens even though the stations lie within about 6 km. The p-value is "
            "again 0.001, the smallest 999 shuffles can give. So nearby stations are alike. In a report, name the "
            "distance as well as the weights. \"Moran's I was 0.174 (inverse great-circle distance weights; "
            "permutation p = 0.001).\""
        ),
        references=("bivand2018", "banerjee2005"),
        terms=("longitude and latitude", "great-circle distance"),
        further=(
            "A map on paper is flat, but the earth is round. Any flat map stretches some places.",
            "Lines of longitude run from pole to pole. They are far apart at the equator and meet at the poles. So "
            "a degree east is long at the equator and short in the far north.",
            "A degree north is about the same length everywhere.",
            "Planes often take the shortest way over the round earth. That way is part of a great circle. Its "
            "length is the great-circle distance.",
            "On a flat map in metres, a few km of curve hardly matter. But degrees are not metres. Even over a few "
            "km, a degree east is shorter than a degree north, away from the equator.",
        ),
    ),
    Entry(
        keys=("table.find_variogram_of", "draw_variogram"),
        checklist=("AC09",),
        title="How fast nearby places stop being alike: the variogram",
        question="Up to what distance are the zinc values at two stations still alike?",
        idea=(
            "Take every pair of stations. Note how far apart they are, and how different their zinc is. Pairs "
            "close together usually differ little. Pairs far apart differ more. Beyond some distance, they differ "
            "as much as any two stations. A variogram shows this. table.find_variogram_of sorts the pairs into "
            "15 bins by distance. For each bin it gives half the average squared difference of the values. That "
            "is the semivariance. Then it fits a curve through the bins. Three numbers describe the curve. The "
            "nugget is where the curve starts, at distance 0. It comes from measurement error, and from change "
            "over shorter distances than you sampled. The partial sill is how far the curve rises above the "
            "nugget. The variogram range is the distance at which the curve levels off. Beyond it, places are "
            "unrelated. The default curve is spherical; of_kind= chooses another. The bins stop at a third of the "
            "diagonal of the box around the places. A common rule trusts a variogram only out to about half the "
            "largest distance, so the bins stay inside it. Pairs far apart are few, so the far end of a variogram "
            "is shaky. chart.draw_variogram draws the bins and the curve."
        ),
        use_when=(
            "Each row is a place with an x and a y in the same units, such as metres.",
            "You want to know how far apart places must be before their values are unrelated.",
            "The places are spread over the area. simplydata adds a note below 30 places.",
        ),
        not_when=(
            "You only want to know whether nearby places are alike. Use table.find_autocorrelation_of with x= "
            "(this chapter).",
            "You want a map of predicted values with their uncertainty from the variogram (kriging). simplydata "
            "cannot do that yet. table.make_map_of fills in a map without an interval (next entry, this chapter).",
            "The places are longitude and latitude. table.find_variogram_of uses flat distances, which are wrong "
            "on degrees. simplydata cannot turn degrees into metres yet (this chapter).",
            "The values drift steadily across the area, such as more zinc further south. The curve then never "
            "levels off. Take the drift out first with table.explain (chapter 8).",
        ),
        code=("help:table.find_variogram_of", "help:draw_variogram"),
        reading=(
            "The first line gives the answer in words. Zinc values become unrelated beyond about 1,894 m, the "
            "variogram range. So stations closer than about 2 km are alike. The area is 6000 m by 4000 m, so many "
            "pairs lie further apart than that. The nugget is 2,177, in squared units of zinc. It is not a "
            "difference in mg/kg: very close stations differ typically by about 66 mg/kg. The partial sill is "
            "4,154: the curve rises by that much above the nugget. So the curve levels off at about 6,300, the "
            "nugget and the partial sill together. About a third of the variance between far-apart stations "
            "(2,177 of about 6,300) is there even at tiny distances. The Method line names R gstat, its 15 bins "
            "and the fitting. The chart shows the bins as dots and the curve as a line. The dots scatter widely "
            "around the curve. With 60 stations each bin holds few pairs, so these numbers are rough. The first "
            "two bins, which set the nugget, hold only 6 and 10 pairs. In a report, write it like this. \"The zinc "
            "variogram levelled off at about 1,894 m (spherical curve; nugget 2,177, partial sill 4,154).\""
        ),
        references=("cressie1985", "pebesma2004", "journel1978"),
        terms=("variogram", "semivariance", "nugget", "partial sill", "variogram range", "kriging"),
        further=(
            "Walk out from one station with a measuring tape. Pick another station at each distance and compare "
            "its zinc with the first.",
            "Next door, the two values are close. A kilometre away, they differ more. Far away, they differ as "
            "much as any two random stations.",
            "Do this for every pair of stations. Group the pairs by distance, and work out how much each group "
            "differs. Then draw it. That picture is the variogram.",
            "It rises and then levels off. Where it levels off, places stop being alike. Where it starts, at "
            "distance 0, tells you how much two samples from one spot would differ.",
            "Few pairs lie very far apart. So the right end of the picture rests on little data. Trust the left "
            "and middle parts most.",
        ),
    ),
    Entry(
        keys=(),
        checklist=("AC11",),
        title="Filling in between points: interpolation",
        question="I measured the height at some points. What is it likely to be at a point in between?",
        idea=(
            "Say you know the height of the ground at a few points. You want it at a point in between, or a whole "
            "map. Filling in between known points is interpolation. table.find_values_at gives the value at "
            "chosen points. table.make_map_of gives it at evenly spaced places across the area, ready for a "
            "contour chart. joined_by= says how the points are joined. \"straight lines\", the default, joins "
            "scattered points into triangles with flat tops. \"smooth triangles\" uses curved tops that meet "
            "without a kink. \"smooth surface\" lays one bendy sheet through all the points, a thin-plate spline. "
            "\"nearest\" copies the value of the nearest point. Each way gives a different map from the same "
            "points. The smoothness comes from the method you choose, not from the data. Interpolation invents no "
            "new information. Between two far-apart points, it can only guess. Places outside the outline of the "
            "points (their convex hull, two entries on) are left empty, unless you ask to go beyond them. Kriging, which uses the variogram and gives each guess an "
            "interval, is not in simplydata yet. Inverse-distance weighting is not in simplydata either."
        ),
        use_when=(
            "You know a value at some points, and want it at points in between.",
            "The value changes smoothly from place to place, such as height or temperature.",
            "You want a map for a contour chart or a heat map.",
        ),
        not_when=(
            "The values are noisy, and you want a smooth trend rather than a surface through every point. Give "
            "joined_by=\"smooth surface\" a smoothness= number, so that it passes near the points (this chapter).",
            "You need an interval for each filled-in value. simplydata cannot give one yet; describe how alike "
            "places are with table.find_variogram_of (this chapter).",
            "You want values outside the outline of the points. Any method only guesses there, so simplydata leaves "
            "them empty unless you set outside= (extrapolation, chapter 7).",
        ),
        code=('underneath:table.find_values_at joined_by="smooth triangles"', "help:table.make_map_of"),
        reading=(
            "The first part uses six points typed in the code, scattered over a square. It asks for the height at two"
            " places in between, joined by smooth triangles. The line says how: the points are joined into Delaunay "
            "triangles, and each triangle gets a curved top. The answer is a small table with the two new heights, "
            "which this code does not show. The second part "
            "uses the practice table \"island\". It holds the height of a made-up island at the points of a 15 by 15 "
            "grid, 225 points in all. Those points are not scattered: they form a full grid. table.make_map_of fills "
            "in 60 by 60 places with a smooth surface, a thin-plate spline through every point. The contour chart "
            "shows the two hills and the sea around them. It looks finer than the grid, but it holds no new "
            "information. Its smooth shape comes from the method. With straight lines the same points would give a "
            "map with sharper edges. In a report, name the method. \"Heights between the measured points were filled "
            "in with a thin-plate spline.\""
        ),
        references=("renka1984", "green1994"),
        terms=("interpolation", "thin-plate spline"),
        further=(
            "You know the height of a hill at a few spots. Between them, you have to guess.",
            "The simplest guess draws straight lines between the spots. It never goes higher than the spots "
            "around it.",
            "A smoother guess lays a bendy sheet through all the spots. It looks nicer, and may be closer to the "
            "truth. But it can also bulge where there is nothing to support it.",
            "Neither guess knows more than the spots you measured. A finer map only looks more detailed.",
            "So choose the way of joining before you look, and say which one you used.",
        ),
    ),
    Entry(
        keys=("table.find_nearest_rows_to",),
        checklist=(),
        title="The nearest places to a point: nearest neighbours",
        question="Which three stations lie nearest to the point where a new pipe will end?",
        idea=(
            "Say a new pipe will end at a point 4000 m east and 1000 m north. You want the stations closest to "
            "it, perhaps to sample them first. table.find_nearest_rows_to gives them. You give the point as a "
            "small dictionary of column names and values. how_many= says how many rows to give. within= gives "
            "every row up to a distance instead. The answer is the rows themselves, nearest first, with their "
            "distance added. The distance is the straight-line distance in the columns given. So the columns "
            "must be in the same units, such as metres east and north. If one column is in metres and another in "
            "km, the metres column would count a thousand times as much as the km column. Rows with an empty cell in those columns are left out, with a note. "
            "Underneath, SciPy keeps the points in a k-d tree. That is a way of storing points that finds the "
            "nearest ones without measuring every distance. This is a tool for finding places, not a test. It "
            "says nothing about whether places are spread at random. Tests of that, such as Ripley's K (a count of "
            "neighbours within each distance), are not in simplydata yet."
        ),
        use_when=(
            "Each row is a place with an x and a y in the same units, such as metres.",
            "You want the few places nearest to one point, or all places within a distance.",
            "The columns are not longitude and latitude, whose degrees are not equal steps.",
        ),
        not_when=(
            "The columns are in different units, such as height and weight. Put them on one scale first, or use "
            "table.find_distances_to_rows_of (chapter 17).",
            "You want to know whether points are clumped or spread out. simplydata cannot test that yet; "
            "table.find_autocorrelation_of tests whether their values are alike (this chapter).",
            "The places are longitude and latitude. Away from the equator, a degree east is shorter than a degree "
            "north. So nearest by degrees can be wrong, and table.find_nearest_rows_to cannot measure on the globe "
            "yet (this chapter).",
        ),
        code=("help:table.find_nearest_rows_to",),
        reading=(
            "The first line names the 3 stations nearest to the point 4000 east, 1000 north. They are rows 0, 43 "
            "and 56, counting from 0 as in Python. It "
            "also says how the distance was measured. The table shows them, nearest first. Each row keeps all its "
            "columns, and a new column gives its distance from the point, in metres. Station S01 lies about 182 m "
            "away, S44 about 233 m and S57 about 620 m. So the third station is much further away than the first two."
            " These stations are the obvious ones to sample first. The answer is a plain table, so other words can "
            "work on it, such as table.find_average_of on its zinc. In a report, name the point and the rule. \"The "
            "three stations nearest to the pipe outlet (straight-line distance) were sampled first.\""
        ),
        references=("bentley1975",),
        terms=("nearest neighbours",),
        further=(
            "Picture pins on a map. You put a finger on one spot and ask which pins are closest.",
            "With a ruler, you could measure the distance to every pin and sort them. For a few pins that is "
            "fine.",
            "With millions of pins it is slow. So the computer stores the pins in a clever order first. Then it "
            "only needs to look at the pins near your finger.",
            "The ruler must measure the same way in every direction. So both map columns must be in the same "
            "units.",
        ),
    ),
    Entry(
        keys=("table.find_fence_around",),
        checklist=(),
        title="The shortest fence around all the points: the convex hull",
        question="What is the smallest area that holds all my stations, and how long is the fence around it?",
        idea=(
            "Say you put a peg in the ground at each station. Then you stretch a rubber band around all the pegs "
            "and let it go. It snaps tight around the outer pegs. That shape is the convex hull. "
            "table.find_fence_around gives it. The answer is the corner rows, going round anticlockwise. It also "
            "prints the number of corners, the area inside and the length of the fence. The area and length are "
            "in the units of the x and y columns. For a map in metres, they are square metres and metres. The hull "
            "is a "
            "plain outline of where you sampled. It is useful to check that a new point lies inside the sampled "
            "area, before you fill in a value there. It is also a first idea of the area a group of animals uses. "
            "It is geometry, not statistics. It has no p-value and no interval. One far-out point stretches it a "
            "lot, so look at the corners. Underneath, SciPy uses Qhull, the same routine as MATLAB and the R "
            "package geometry."
        ),
        use_when=(
            "Each row is a point with an x and a y in the same units.",
            "You want the outline of where the points lie, its area or its length.",
            "There are at least 3 points that do not all lie on one line.",
        ),
        not_when=(
            "You want the area around each point, not around all of them. Use table.find_regions_around_points "
            "(next entry, this chapter).",
            "The points are longitude and latitude. The area would come out in square degrees, which are not "
            "equal in size. simplydata cannot turn degrees into metres for x= and y= yet (this chapter).",
            "One or two far-out points would make the fence much too big. Check the smallest and biggest x and y "
            "first with table.find_smallest_of and table.find_biggest_of (chapter 1).",
        ),
        code=("help:table.find_fence_around",),
        reading=(
            "The first line gives the fence: 10 corners, an area of 1.90548e+07 and a length of 16903.8. The "
            "e+07 means times 10 million, so 1.90548e+07 is about 19 million. The units are those of east and "
            "north, so the area is about 19 million square metres. That is 19 square "
            "km. The fence is about 17 km long. The whole area of the map is 6000 by 4000 m, or 24 square km. "
            "So the stations cover most of it. The table lists the 10 corner stations, in order round the fence. "
            "Each keeps all its columns. In a report, write it like this. \"The 60 stations covered about 19 square km, "
            "the area inside their convex hull.\""
        ),
        references=("barber1996",),
        terms=("convex hull",),
        further=(
            "Hammer a nail into a board at each point. Stretch a rubber band around all the nails and let it go.",
            "The band snaps against the outer nails and runs straight between them. The nails inside do not "
            "touch it.",
            "The shape of the band is the convex hull. It is the smallest shape with no dents that holds every "
            "point.",
            "It is a drawing tool, not a test. It tells you where you looked, not what you found. One stray "
            "point far out can stretch it a lot.",
        ),
    ),
    Entry(
        keys=("table.find_triangles_between_points", "table.find_triangles_between_points containing=",
              "table.find_regions_around_points", "table.find_regions_around_points longitude="),
        checklist=(),
        title="Triangles between points and regions around them: Delaunay triangles and Voronoi regions",
        question="How do I join my stations into triangles, and which part of the area is closest to each station?",
        idea=(
            "Say you want to join your stations into a net of triangles. Many nets are possible. The Delaunay "
            "triangles avoid long thin ones as far as they can. No station lies inside the circle through the corners of any "
            "triangle. table.find_triangles_between_points gives them, one row per triangle, with the rows of "
            "its corners. Corner rows count from 0, as in Python. containing= gives the triangle that holds each "
            "of some points. These triangles are what interpolation with straight lines uses. Now ask the "
            "opposite question. Which part of the area is closer to one station than to any other? Each such "
            "part is a Voronoi region. table.find_regions_around_points gives one row per station, with its "
            "corners and its area. Regions at the edge reach out without end. They are open, and their area has no "
            "end, so simplydata gives none. "
            "longitude= and latitude= give regions on the round earth, with areas in square km. The triangles and "
            "the regions are two views of one structure. Both are geometry, not statistics. They have no "
            "p-values. They help to share out an area among stations, or to find the station that stands for a "
            "place."
        ),
        use_when=(
            "Each row is a point with an x and a y in the same units, or a longitude and latitude.",
            "You want a net of triangles between the points, or the area closest to each point.",
            "There are at least 3 points, no two at the same place, not all on one line.",
        ),
        not_when=(
            "You want only the outline around all the points. Use table.find_fence_around (previous entry, this "
            "chapter).",
            "You want values in between the points. Use table.find_values_at (this chapter).",
            "You want to know whether the points are clumped. simplydata cannot test that yet; the areas from "
            "table.find_regions_around_points only describe it (this chapter).",
        ),
        code=("help:table.find_triangles_between_points", "help:table.find_regions_around_points",
              "underneath:table.find_regions_around_points longitude="),
        reading=(
            "The first line says that the 60 stations are joined into 108 triangles. The table shows the first 5. "
            "Each row gives the triangle's number, the rows of its three corners and their east and north. The next "
            "line says that the point 4000 east, 1000 north lies inside one of the triangles. The second part gives "
            "the region around each station. 50 regions are closed and 10 are open. The open ones belong to the 10 "
            "corner stations of the fence in the previous entry. Their regions reach out without end, so the table "
            "gives no area. The table shows each region's number of corners, whether it is open "
            "and the places of its corners. Its area column is hidden by the dots in the middle. The last part uses 8"
            " points spread over the whole earth, typed in the code. It gives the area of each region in square km. "
            "Together the 8 areas add up to about 510 million square km, the area of the whole earth. In a report, "
            "say what the regions were used for. \"Each station stood for its Voronoi region: the part of the fjord "
            "closer to it than to any other.\""
        ),
        references=("okabe2000", "barber1996"),
        terms=("Delaunay triangles", "Voronoi region"),
        further=(
            "Put a few towns on a map. Draw lines between neighbouring towns, so that the map is cut into "
            "triangles.",
            "There are many ways to do this. One way avoids long thin triangles. Its triangles are as round as "
            "they can be. These are the Delaunay triangles.",
            "Now give each town the land that is closer to it than to any other town. Each town gets a patch "
            "with straight edges. These patches are the Voronoi regions.",
            "A town at the edge of the map gets a patch that goes on for ever. Its area has no end.",
            "The triangles and the patches belong together. Each edge of a patch lies halfway between two "
            "neighbouring towns. It runs at a right angle to the side of the triangle that joins them.",
        ),
    ),
    # ---------------------------------------------------------------- extremes
    Entry(
        keys=("table.find_return_levels_of", 'table.fit_distribution_to distribution="gev"'),
        checklist=("AB07",),
        title="The largest value of each year: block maxima, the GEV curve and return levels",
        question="How high will the sea reach once in 100 years, and how sure can I be?",
        idea=(
            "Say you have the highest sea level of each year for 65 years. You want the level of a flood that "
            "comes about once in 100 years. When each block holds many values, the largest values of the blocks, "
            "such as years, roughly follow their own family of curves. A block here is a stretch of time. It is "
            "not the block of an experiment in chapter 8. The family is the GEV distribution. The location says "
            "where the curve sits, and the scale how widely it spreads. The shape says how heavy the upper tail "
            "is. At 0 it is the Gumbel curve. Above 0, the upper tail is heavy and has no limit: very high values "
            "are less rare than at 0. Below 0, the values have an upper limit. table.fit_distribution_to with distribution=\"gev\" fits the curve. "
            "table.find_return_levels_of goes on to the return levels. The 100-year return level is the level "
            "with a 1-in-100 chance of being reached in any one year. It does not come exactly once every 100 "
            "years. It can come twice in a decade, or not in 200 years. Its interval is wide, and it leans "
            "upwards. So simplydata gives profile-likelihood intervals, which allow for that. Going far beyond "
            "the years you have is guesswork. The curve also assumes the sea stays the same over the years. A "
            "curve with a trend is not in simplydata yet."
        ),
        use_when=(
            "Each row is the largest value of one block, such as a year.",
            "There are many blocks: simplydata adds a note below 15.",
            "The sea, or the rain, behaves the same way over the years, with no trend.",
        ),
        not_when=(
            "You have daily readings, not yearly largest values. simplydata refuses them; use values_above= "
            "(this chapter), or take the yearly largest first with table.find_biggest_of (chapter 1).",
            "The sea is rising over the years. The curve assumes it is not. Check with table.find_trend_of "
            "(chapter 18); a curve with a trend is not in simplydata yet.",
            "You have few years and want a 1000-year level. No method can give it well; report the shorter "
            "return periods with once_in= (this chapter).",
        ),
        code=('underneath:table.fit_distribution_to distribution="gev"', "help:table.find_return_levels_of"),
        reading=(
            "The table \"sea_levels\" holds the highest sea level of each year at a made-up town, 1923 to 1987. The "
            "first part fits the GEV curve to the 65 values. The location is 3.86 m and the scale 0.195 m. The shape "
            "is -0.136. Its interval, in the second part, runs from -0.279 to 0.006. It includes 0, so the data "
            "cannot tell this tail from that of a Gumbel curve, the case with shape 0. A tail with an upper limit "
            "fits too. The second part gives the return levels. The"
            " 10-year level is 4.24 m, with a 95 % interval from 4.16 to 4.34 m. A level of 4.53 m is reached on "
            "average once in 100 years: a 1-in-100 chance in any one year. Its interval runs from 4.41 to 4.84 m. "
            "That interval is more than twice as wide as the 10-year one. It is not centred on 4.53 either: it "
            "reaches further up than down. In a report, write it like this. \"The 100-year return level was 4.53 m (95"
            " % profile-likelihood CI 4.41 to 4.84 m).\""
        ),
        references=("coles2001", "gilleland2016"),
        terms=("block maxima", "GEV distribution", "extreme-value shape", "return level", "return period"),
        further=(
            "Write down the highest sea level of each year. Over 65 years you get 65 numbers. Each one is the top "
            "of its year.",
            "Such tops do not follow the bell curve. They usually lean towards high values. "
            "They follow a family of their own.",
            "Once that curve fits, you can ask about rare levels. Which level has a 1 in 100 chance each year?",
            "That level is not a promise of one flood per century. It is like a die with 100 sides. Each year you "
            "roll once. Two floods can come close together.",
            "The rarer the level, the less your data say about it. A 100-year level from 65 years is already a "
            "stretch. A 1000-year level is mostly guesswork.",
        ),
    ),
    Entry(
        keys=("draw_threshold_check",),
        checklist=(),
        title="Choosing the threshold: the mean excess and the shape at many thresholds",
        question="I want to use every very wet day. Above how many mm does a day count as very wet?",
        idea=(
            "Yearly largest values throw much away. A wet year may have five big storms, and only one counts. "
            "Another way uses every value above a threshold, such as 20 mm of rain in a day. But which threshold? "
            "Too low, and ordinary days creep in. The curve for extremes then fits badly, and the answer is "
            "biased. Too high, and few values are left. The answer then wobbles a lot. "
            "chart.draw_threshold_check helps to choose. between= gives the lowest and highest threshold to try. "
            "The top panel shows the mean excess. For each threshold, it is the average amount by which the values "
            "above it exceed it. Above a good threshold it runs along a straight line, within its interval band. "
            "The bottom panel fits the generalised Pareto curve (next entry) at 10 thresholds. It shows its shape, "
            "with an interval. Above a good threshold "
            "the shape stays about level. Choose the lowest threshold above which both hold. Both panels are "
            "rough, so the choice needs judgement. Say which threshold you chose and why. simplydata refuses a "
            "highest threshold with fewer than 10 values above it."
        ),
        use_when=(
            "You have many readings in time, such as daily rain, and want to use the high ones.",
            "You need a threshold for values_above= of table.find_return_levels_of.",
            "There are tens of values above the thresholds you try.",
        ),
        not_when=(
            "Each row is already the largest value of a year. Use table.find_return_levels_of without "
            "values_above= (previous entry, this chapter).",
            "You want a threshold set by a rule, such as a flood warning level. Use that level with "
            "values_above= (next entry, this chapter), and check it here.",
            "You want to see the spread of all values, not only the high ones. Use chart.draw_density (chapter 1).",
        ),
        code=("help:draw_threshold_check",),
        reading=(
            "The table \"rain\" holds 10 years of made-up daily rain. The chart tries thresholds from 10 to 30 mm. The "
            "line under the code says how to read the two panels. In the top panel, the mean excess climbs roughly "
            "along a line up to about 21 mm. Above that it bends to about level, but its interval band widens fast. "
            "That band is so wide that one straight line from 10 mm still fits inside it. In the bottom panel, the "
            "shape stays roughly level over the whole range, within its intervals. Those intervals also widen as "
            "the threshold rises, since fewer days lie above it. So the rule of the idea allows a threshold as low "
            "as about 10 mm. The panels do not point to one exact threshold. The next entry uses 20 mm, just below "
            "the bend. That keeps only the very wet days, which guards against bias, but it costs wider intervals. "
            "It still leaves 89 days above it, well over the 30 below which simplydata adds a note. "
            "In a report, give the range you checked and the threshold you used. \"Thresholds from 10 to 30 mm were "
            "checked; 20 mm was used.\""
        ),
        references=("coles2001", "gilleland2016"),
        terms=("threshold", "mean excess"),
        further=(
            "Imagine a high-jump bar. You keep only the jumps that clear it.",
            "Set the bar low, and ordinary jumps get in. They do not tell you much about the very best jumps.",
            "Set it high, and only a handful clear it. Then any answer from them wobbles a lot.",
            "So you look for the lowest bar at which the jumps above it already behave like top jumps. The two "
            "pictures help you see where that starts.",
            "No picture gives an exact answer. Two careful people may choose a little differently. That is why "
            "you say which bar you chose.",
        ),
    ),
    Entry(
        keys=("table.find_return_levels_of values_above=",
              'table.fit_distribution_to distribution="generalised pareto"'),
        checklist=("AB08",),
        title="Peaks over a threshold: the generalised Pareto curve",
        question="Using every day above 20 mm, how much rain falls in a day once in 10 years?",
        idea=(
            "Say you keep every day with more than 20 mm of rain. The amounts above 20 mm follow their own family "
            "of curves: the generalised Pareto distribution. It has a scale and a shape, and the shape means the "
            "same as for the GEV. table.fit_distribution_to with distribution=\"generalised pareto\" fits it to "
            "the amounts above the threshold. table.find_return_levels_of with values_above=20 does the whole "
            "job. It needs sorted_by= with the dates, to know how many readings make a year. It fits the curve, "
            "gives return levels with profile-likelihood intervals, and checks the shape. This is called peaks "
            "over threshold. It uses more of the data than yearly maxima. There is a catch. One storm can give "
            "several wet days in a row. They are not independent. The extremal index measures this, from 0 to 1. "
            "Near 1, very wet days come one at a time. Below 0.7, simplydata adds a note that they come in "
            "bursts. Keeping one peak per burst is called declustering. simplydata does not do it for you yet. "
            "The curve also assumes the rain stays the same over the years."
        ),
        use_when=(
            "You have evenly spaced readings in time, such as daily rain, with dates.",
            "You chose a threshold with chart.draw_threshold_check. simplydata adds a note below 30 values above it.",
            "The very high values come mostly one at a time.",
        ),
        not_when=(
            "Each row is the largest value of a year. Use table.find_return_levels_of without values_above= "
            "(this chapter).",
            "The high values come in bursts, one storm giving several wet days. Keep one peak per burst first; "
            "simplydata cannot do that for you yet, but table.keep_rows_where can keep chosen rows (chapter 1).",
            "Some days are missing. simplydata refuses gaps; use the yearly largest values instead, with "
            "table.find_return_levels_of (this chapter).",
            "The rain is changing over the years. Check with table.find_trend_of (chapter 18); a curve with a "
            "trend is not in simplydata yet.",
        ),
        code=('underneath:table.find_return_levels_of values_above=',
              'underneath:table.fit_distribution_to distribution="generalised pareto"'),
        reading=(
            "The first part uses the 10 years of daily rain, with the threshold of 20 mm from the previous entry. The "
            "line after the one about the dates says that 89 of the 3,653 days lie above 20 mm. The next line gives the 10-year return level:"
            " 75.7 mm in a day. That is the daily rain with about a 1-in-10 chance of being reached in any one year. "
            "Its 95"
            " % interval runs from 58.9 to 133 mm. It is wide and lopsided, as return levels often are. The shape is "
            "0.207, but its interval runs from -0.033 to 0.447. It includes 0, so the data cannot tell a heavy tail "
            "from a plain one. The last line gives the extremal index: 1.00. So the very wet days come mostly one at "
            "a time, and declustering is not needed here. The second part fits the curve to the 89 amounts above 20 "
            "mm on their own, and gets the same scale (7.52) and shape (0.207). In a report, write it like this. "
            "\"The 10-year daily rain was 75.7 mm (generalised Pareto curve above 20 mm; 95 % profile-likelihood CI "
            "58.9 to 133 mm).\""
        ),
        references=("davison1990", "coles2001", "ferro2003"),
        terms=("peaks over threshold", "generalised Pareto distribution", "extremal index", "declustering"),
        further=(
            "Keep every day with more than 20 mm of rain. Then look only at how much more than 20 mm fell.",
            "Those extra amounts follow a curve of their own. Small extras are common. Large extras are rare, and "
            "how rare depends on the shape.",
            "This uses every very wet day, not only the wettest day of each year. So it uses more of your data.",
            "One storm can bring three wet days in a row. They are not three separate events. Counting them as "
            "three makes the answer look surer than it is.",
            "So check whether the wet days come in bursts. If they do, keep only the wettest day of each burst.",
        ),
    ),
]
