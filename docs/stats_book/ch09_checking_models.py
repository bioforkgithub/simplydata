"""Chapter 9 of "Statistics with simplydata": checking, comparing and choosing models.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

ENTRIES = [
    # ---------------------------------------------------------------- checking one model
    Entry(
        keys=("table.check_model_of",),
        checklist=("O01", "O03", "O13"),
        title="Looking at the leftovers: residual pictures",
        question="Does my model keep the promises that its effects and p-values rest on?",
        idea=(
            "A model makes a few promises. Its p-values and intervals hold only if it keeps them. Some broken promises "
            "also make its effects wrong. The residuals show whether it does. A residual is what is left of a row's value after the model's guess (chapter 7). "
            "check_model_of fits the model of table.explain and draws four pictures, as R does. The first puts the "
            "residuals against the fitted values, the model's guesses for the rows. An even band around 0 means the "
            "form of the model fits. A curve means the model misses a bend. The second is a Q-Q plot of the "
            "residuals (chapter 2). Dots on the line mean the residuals are bell-shaped. For a yes-or-no outcome they "
            "need not be. With many rows, a little "
            "lopsidedness matters less for the p-values. It still matters for prediction intervals (chapter 8). "
            "The third is the scale-location picture. Its line is flat when the spread is the same everywhere. The "
            "fourth shows leverage and Cook's distance, which come later in this chapter. One promise has no "
            "picture: the rows must be independent. Judge that from how the data were collected. For a yes-or-no "
            "outcome, a fifth picture shows calibration. The next entry looks at one column at a time."
        ),
        use_when=(
            "You have fitted a model with table.explain and want to trust its p-values.",
            "You want to see where a model fails, not only whether it fails.",
            "The outcome is a number, yes or no, or a count.",
            "You check every model before you report it.",
        ),
        not_when=(
            "You want the checks as numbers in a table. Use show=\"numbers\" (this chapter).",
            "You want to know which rows pull the model most. Use table.show_rows_that_pull_model (this chapter).",
            "The rows are in time order. Add sorted_by= for the tests of time order (this chapter).",
            "The rows come in groups and the model has grouped_by=. The check then draws the pictures of a mixed "
            "model; chapter 12 explains such models.",
        ),
        code=("help:table.check_model_of",),
        reading=(
            "The first part checks marks from hours and breakfast. In the first picture, the dots form an "
            "even band around 0, and the smooth line stays flat: the form fits. In the Q-Q plot, the dots lie close "
            "to the line. The scale-location line is nearly flat, so the spread is even. No row has a Cook's distance "
            "above 0.5. Two tests of equal spread agree (p = 0.783 and "
            "p = 0.804). The Harvey-Collier test flags a problem (p = 0.007). It reads the rows in table order, and "
            "this table is sorted by school. Pupils of one school are alike, so the flag points to rows that are not "
            "independent. Then this plain model's p-values cannot be trusted. The second part checks a yes-or-no "
            "model of passing. Its Brier score is 0.185. Always guessing the share of yes would give 0.246, so the "
            "model's chances help. The Hosmer-Lemeshow test gives chi-square = 4.42 with 8 degrees of freedom "
            "(p = 0.817), so it finds no misfit. That is no proof of a good fit: the test has little power and "
            "depends on the grouping. The last part gives each school its own level with grouped_by=\"school\". "
            "In a report, write it like this. \"Residual plots showed no clear curve and no clear change in spread. "
            "Pupils of the same school were alike, so the model was fitted with school as a group.\""
        ),
        references=("cook1977", "hosmer1997", "vancalster2019", "brier1950"),
        terms=("scale-location picture", "calibration", "Brier score", "Hosmer-Lemeshow test"),
        further=(
            "A model is a rule that makes a guess for each row. For a pupil with 5 hours of study and breakfast, "
            "the rule guesses a mark. The real mark is a bit higher or lower. That gap is the residual.",
            "If the rule is good, the gaps look like plain luck. They are sometimes up and sometimes down. They are "
            "about as big for low guesses as for high ones. Most are small, and a few are large.",
            "If the gaps follow a pattern, the rule has missed something. Say the gaps are all above 0 for the "
            "lowest and highest guesses. Then the real link bends, and a straight line cannot follow it.",
            "The pictures make such patterns easy to see. Look at them before you trust any p-value of the model.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E2: O20 (pictures of each column)
    Entry(
        keys=('table.check_model_of show="what each column adds"', 'table.check_model_of show="bends in each column"'),
        checklist=("O20",),
        title="One column at a time: added-variable and component-plus-residual pictures",
        question="The four pictures look at the whole model. How do I see what each column adds, and whether it "
                 "bends?",
        idea=(
            "Say a model explains the prestige of 102 jobs from their income, education and share of women. The four "
            "pictures of the entry before cannot say which column a problem comes from. show=\"what each column adds\" draws "
            "an added-variable picture for each effect. It takes out of the outcome what the other columns explain. It does "
            "the same for the column itself, then plots the two leftovers. The slope of the line is the column's effect in "
            "the whole model, the number table.explain gives. A dot far from the rest can pull that effect. show=\"bends in "
            "each column\" draws a component-plus-residual picture for each number column. Each dot is the column's part of "
            "the model's guess, plus the row's residual. The dashed straight line is what the model assumes. statsmodels "
            "draws only that line; simplydata adds a LOWESS line (chapter 7). If it bends away from the dashed line, the "
            "column may need a curve. Textbooks call an added-variable picture a partial regression plot. They call a "
            "component-plus-residual picture a partial residual plot. A group column gets one for each group but the first. "
            "simplydata gives it no bends picture; R car draws boxes for it. An interaction gets only an added-variable "
            "picture. simplydata draws both for least squares only; R car also draws them for yes-or-no and count models. "
            "Its smooth line differs a little from LOWESS."
        ),
        use_when=(
            "The model is fitted by least squares to a number outcome, with two or more columns.",
            "The four pictures show a problem, and you want to know which column it comes from.",
            "You want to see which rows pull one effect.",
            "You want to know if a number column needs a curve.",
        ),
        not_when=(
            "The outcome is yes or no, or a count. simplydata draws these pictures for least squares only. Use "
            "table.check_model_of without show= (this chapter), or R car's avPlots() and crPlots().",
            "You model groups or time order with grouped_by= or sorted_by=. These pictures leave that out, so "
            "simplydata refuses show= then; use table.check_model_of without show= (this chapter).",
            "You look for bends, and the model has an interaction. Check bends in a model without the interaction "
            "first, then put it back with table.explain (chapter 8).",
            "You want a list of the rows that pull the model most. Use table.show_rows_that_pull_model (this "
            "chapter).",
        ),
        code=("case:table.check_model_of|Prestige, as the book reads it from R: the effects of income, education and "
              "women that the lines of the added-variable pictures have as their slopes (the pictures are drawn, "
              "not compared)",),
        reading=(
            "The code reads \"Prestige\" from R: 102 Canadian jobs, all used. The prestige score comes from a survey in the "
            "mid-1960s. Pay, schooling and women come from the 1971 census. In the straight model, each extra dollar of "
            "average pay goes with 0.00131 more points of prestige. Each extra year at school goes with 4.19 more. The "
            "percent of women has p = 0.770, so the data cannot tell if it matters. The first page shows what each column "
            "adds. Income and education have clear slopes, and women a nearly flat line. In the income picture, general "
            "managers and physicians lie far to the right. They can pull its line. The second page looks for bends. For "
            "education, the LOWESS line stays close to the dashed line. For income, it climbs steeply up to about 10,000 "
            "dollars, then rises more slowly. The last code lets income follow a curve, with 3.65 effective degrees of "
            "freedom. The adjusted R squared rises from 0.792 to 0.831, and education's effect falls to 3.48. The effect of "
            "women even changes sign, now with p = 0.045. The curve was chosen from the pictures, so that is weak evidence. "
            "What the model says about women hangs on the shape of income. In a report, write: \"Component-plus-residual "
            "plots showed that prestige rose more slowly with income above about 10,000 dollars. So income entered as a "
            "smooth curve (3.65 effective degrees of freedom).\""
        ),
        references=("velleman1981", "larsen1972", "cleveland1979", "fox2019"),
        terms=("added-variable picture", "component-plus-residual picture"),
        further=(
            "Say a model guesses the price of a house from its size and its age. Big houses also tend to be newer. So "
            "a plain plot of price against size mixes up the two.",
            "An added-variable picture takes out of the price what age explains. It takes out of the size what age "
            "explains too. Then it plots what is left of one against what is left of the other.",
            "The slope of that cloud is the effect of size, with age held fixed. A dot far from the rest is a house "
            "that pulls that effect on its own.",
            "A component-plus-residual picture asks another question. Is the link with size really a straight line? "
            "If the smooth line clearly curves, a straight line may be the wrong shape for size.",
            "Take care when size and age are tied together by a curve. Then the picture can show a bend that is not "
            "really there.",
        ),
    ),
    Entry(
        keys=('table.check_model_of show="numbers"',),
        checklist=("O02", "O05"),
        title="The check as numbers: tests of equal spread and variance inflation factors",
        question="Is the spread of the residuals the same everywhere, and are my columns too much alike?",
        idea=(
            "Pictures are the best check, but a report may need numbers. show=\"numbers\" gives back what "
            "check_model_of prints, as a table with one row per number. Two rows test equal spread. The "
            "Breusch-Pagan test asks if the size of the residuals goes with the columns of the model. White's test "
            "also tries their squares and products, so it can catch a curved pattern in the spread. simplydata uses "
            "Koenker's form of the Breusch-Pagan test, which does not need bell-shaped residuals. Uneven spread does "
            "not make the effects wrong. It can make their intervals and p-values wrong. robust_errors= on "
            "table.explain allows for it (chapter 8). Other rows hold each column's variance inflation factor. "
            "It measures linked columns, which textbooks call collinearity: columns so alike that their effects are "
            "hard to tell apart. "
            "A factor of 1 means no link with the other columns. A factor of 4 means the wobble of the effect is "
            "twice what it would be with no link. Many books take a factor above 5 or 10 as a warning. That is only a "
            "rule of thumb: with many rows, an effect can still be pinned down well. The model as a whole can still "
            "predict well."
        ),
        use_when=(
            "You want the numbers of the check in a table, to keep or to report.",
            "You want to know if columns of the model are linked with each other.",
            "The model is fitted by least squares, or is a model for yes or no.",
        ),
        not_when=(
            "The model has grouped_by=. Its check is pictures only: use table.check_model_of without show= "
            "(this chapter).",
            "You want a test to decide alone if the model is fine. With many rows the tests flag harmless "
            "differences; look at table.check_model_of's pictures too (this chapter).",
            "Two columns are linked because one is made from the other, such as hours and hours squared. A high "
            "factor is expected then; use with_knots= on table.explain for curves (chapter 8).",
        ),
        code=('underneath:table.check_model_of show="numbers"',),
        reading=(
            "This model has hours and sleep. 19 rows have an empty cell, so 161 rows are used. The Breusch-Pagan "
            "test gives chi-square = 2.11 with 2 degrees of freedom. If the spread were truly even, a "
            "chi-square this big or bigger would turn up in about 35 studies of 100 (p = 0.348). White's test gives "
            "chi-square = 2.18 with 5 degrees of freedom (p = 0.824). So there is no clear sign of uneven spread. "
            "A large p-value does not show that the spread is even, as the printout says. Hours and sleep each "
            "have a variance inflation factor of 1.01. So they are hardly linked at all. The Harvey-Collier flag "
            "is the subject of the next entry. The last line says the table holds 12 numbers. The code then keeps "
            "only the row of the Breusch-Pagan test. In a report, write it like this. \"There was no clear sign of uneven "
            "spread (Breusch-Pagan test: chi-square = 2.11, df = 2, p = 0.348).\""
        ),
        references=("breusch1979", "koenker1981", "white1980", "obrien2007"),
        terms=("Breusch-Pagan test", "White's test", "linked columns", "variance inflation factor"),
        further=(
            "The spread of the residuals is how far the dots lie from the model's line. In a good model, that "
            "distance is about the same at every part of the line.",
            "Sometimes it is not. Big shops may have bigger swings in sales than small shops. Then the dots fan out "
            "as the line goes up. The model's effects can still be right. But it is too sure of itself in some "
            "places, so its p-values are off.",
            "Columns can also get in each other's way. Say two columns almost always move together, like height "
            "in centimetres and height in inches. Then the model cannot tell which one does the work. It can split "
            "the effect between them in many ways that fit almost equally well. So each effect wobbles a lot.",
        ),
    ),
    Entry(
        keys=('table.check_model_of show="numbers" (Rainbow, Goldfeld-Quandt, Harvey-Collier)',),
        checklist=("O07",),
        title="Tests for a missed bend: the RESET, Harvey-Collier and Rainbow tests",
        question="Does my model miss a bend in the link between the outcome and a column?",
        idea=(
            "A straight-line model can miss a bend. The first picture of the check shows it best. Four tests look "
            "for it in numbers. The RESET test adds the squares and cubes of the fitted values to the model. If "
            "they help, the line misses a bend. The Lagrange multiplier test is like it, but adds the squares of the "
            "columns instead. The Harvey-Collier test fits the model again and again, one more row each time. Each new row "
            "is guessed from the rows before it. If the line fits, these guesses are wrong by 0 on average. The "
            "Rainbow test fits the middle half of the rows alone and compares it with the fit on all of them. Here, as "
            "in statsmodels and R, these last two read the rows in table order. Utts's own Rainbow test takes the rows "
            "nearest the centre of the columns, so order does not matter there. So they mean most when the "
            "rows are sorted by a column of the model, or by time. In a table sorted by group, a flag may mean that "
            "the rows of a group are alike. The "
            "Goldfeld-Quandt test reads the rows in order too. It asks if the second half is more spread out than "
            "the first."
        ),
        use_when=(
            "You want a number to go with the first picture of the check.",
            "The outcome is a number and the model is fitted by least squares.",
            "For the Harvey-Collier and Rainbow tests: the rows are sorted by a column of the model.",
        ),
        not_when=(
            "The rows are sorted by group, such as by school. A flag may then mean the rows of a group are alike; "
            "fit the model with grouped_by= (chapter 12), and trust the RESET test for a bend.",
            "You already expect a curve. Fit it with with_knots= on table.explain (chapter 8).",
            "The rows are in time order and you want to know if neighbours are alike. Use sorted_by= (this "
            "chapter).",
        ),
        code=('underneath:table.check_model_of show="numbers" (Rainbow, Goldfeld-Quandt, Harvey-Collier)',),
        reading=(
            "The model is the one of the entry before: marks from hours and sleep, on 161 rows. The printout names "
            "only the tests that flag a problem. Here that is the Harvey-Collier test, with p = 0.0009. If the line "
            "truly fitted, guesses this far off would turn up in fewer than 1 in 1000 studies. But the note under it "
            "warns that the test reads the rows in table order. This table is sorted by school, and pupils of one "
            "school are alike. The RESET test and the Lagrange multiplier test do not depend on the order, and they "
            "do not flag. Neither does the Rainbow test. So the flag points to the schools, not to a bend. To check, "
            "sort the table by hours and run the check again. The plain model's p-values cannot be trusted here; "
            "fit it with grouped_by=\"school\", as in the first entry. The code keeps the row of the Rainbow test. "
            "In a report, write it like this. \"The Harvey-Collier test flagged a bend (p = 0.0009), but it reads the "
            "rows in table order, and the table was sorted by school. The RESET test, which does not depend on the "
            "order, did not flag.\""
        ),
        references=("ramsey1969", "harvey1977", "utts1982", "godfrey1988"),
        terms=("RESET test", "Harvey-Collier test", "Rainbow test", "Goldfeld-Quandt test"),
        further=(
            "A straight line goes up by the same amount for each step. Real links often do not. Marks may rise fast "
            "for the first hours of study and then level off.",
            "If you draw a straight line through such a link, it misses in a pattern. It is too low in the "
            "middle, and too high at both ends. The tests look for that pattern.",
            "Some of the tests look at the rows in the order they sit in the table. That order may have nothing "
            "to do with the model. If the table lists all pupils of one school, then the next school, the tests "
            "may notice the schools instead. So always ask how the table is sorted before you read them.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps: F9 (Box-Tidwell)
    Entry(
        keys=('table.check_model_of outcome="yes or no" (Box-Tidwell)',),
        checklist=("O31",),
        title="A straight line on the log-odds scale: the Box-Tidwell test",
        question="In a model for yes or no, does each number column act in a straight line, or does it bend?",
        idea=(
            "A model for yes or no, such as passing a test, works on the log of the odds (chapter 10). It "
            "assumes that each number column moves the log-odds in a straight line. One more hour of study adds "
            "the same amount, whether it is the first hour or the tenth. If the true effect bends, the model gets "
            "the chances wrong at some hours. check_model_of with outcome=\"yes or no\" adds the Box-Tidwell "
            "test. For each number column it adds one more term: the column times its own log. Then it fits the "
            "model again and asks if that term matters. A small p-value means the column bends. A large one means "
            "the data give no clear sign of a bend. That does not show that the line is straight. The test takes "
            "a log, so it needs values above 0. Columns with 0 or below are left out with a note. The same check "
            "also gives the calibration picture, the Brier score and the Hosmer-Lemeshow test of the model."
        ),
        use_when=(
            "You fit a model for yes or no with one or more number columns.",
            "You want to know if a number column acts in a straight line on the log-odds scale.",
            "Every value of the column is above 0.",
        ),
        not_when=(
            "The column has values of 0 or below. The test is left out; fit a curve with with_knots= in "
            "table.explain (chapter 8) and compare the models.",
            "The outcome is a number. Use the tests for a missed bend, show=\"numbers\" in "
            "table.check_model_of (this chapter).",
            "You already know the effect bends. Fit the curve directly with with_knots= in table.explain "
            "(chapter 8).",
        ),
        code=('underneath:table.check_model_of outcome="yes or no" (Box-Tidwell)',),
        reading=(
            "The code models \"passed\", a yes-or-no column of the made-up table \"school\", from hours and "
            "sleep. 19 rows have an empty cell, so 161 rows are used. The printout first names the five pictures "
            "of the check. The Brier score is 0.177. Always guessing the share of passes would give 0.247, so the "
            "model does better. The Hosmer-Lemeshow test gives p = 0.830, so it finds no clear misfit. Then comes "
            "the Box-Tidwell line. It finds no clear sign that either column bends: each of the 2 p-values is "
            "0.05 or above. As the printout says, the data cannot tell. Hours and sleep each have a variance "
            "inflation factor of 1.05, so they are hardly linked. The last lines keep the Box-Tidwell row of "
            "hours from the table of numbers. The pupils come from 12 schools, so with real data like these, "
            "use grouped_by= (chapter 12). In a report, write: \"The Box-Tidwell test gave no clear sign of a "
            "bend (each p-value 0.05 or above).\""
        ),
        references=("box1962", "hosmer2013"),
        terms=("Box-Tidwell test",),
        further=(
            "A model for yes or no turns a straight line into chances. The line lives on the log-odds scale, "
            "where each hour of study adds the same amount.",
            "Real effects can bend. The first hours of study may help a lot, and later hours less. Then a straight "
            "line gets some chances wrong.",
            "The Box-Tidwell test adds a small bend to each column and checks if the bend helps. If it clearly "
            "helps, fit a curve instead. If it does not, the straight line may do, but the test cannot prove it.",
        ),
    ),
    Entry(
        keys=("table.check_model_of sorted_by=",),
        checklist=("O06",),
        title="Residuals in time order: Durbin-Watson, Breusch-Godfrey and tests of steady effects",
        question="Are the residuals of rows close in time alike?",
        idea=(
            "Rows measured one after another are often alike. Today's sales tend to be close to yesterday's. Then "
            "the residuals of next-door days are often alike too. The model treats each row as new information. So it "
            "is too sure of itself: its intervals are too narrow and its p-values too small. sorted_by= puts the "
            "rows in time order and adds the tests that need that order. The Durbin-Watson statistic looks at "
            "next-door residuals. Near 2 means they are not alike. Towards 0 means they are. The Breusch-Godfrey "
            "test asks the same for residuals up to rows_back= rows apart. The ARCH test asks if the spread comes "
            "in bursts. The OLS-CUSUM test and Hansen's test ask if the effects stay the same over time. A fifth "
            "picture draws the CUSUM line, which should stay between its bounds. Each date must be in the table "
            "once only, so the order is clear. The printout names only the tests that flag a problem."
        ),
        use_when=(
            "The rows are measured over time, such as days or months.",
            "You want to know if next-door residuals are alike.",
            "You want to know if the effects change over time.",
            "Each time is in the table once only.",
        ),
        not_when=(
            "The rows are alike because they come in groups, not in time. Use grouped_by= (chapter 12) or "
            "robust_errors= on table.explain (chapter 8).",
            "Next-door residuals are alike and you want honest p-values. Use robust_errors=\"in time order\" on "
            "table.explain (chapter 8).",
            "You want to forecast the series itself. Use table.forecast (chapter 18).",
        ),
        code=("underneath:table.check_model_of sorted_by=",),
        reading=(
            "The code keeps the 90 days of the shop Northgate. 7 rows have an empty cell, so 83 days remain. The "
            "model explains sales from customers, with the days in date order. The two tests of equal spread both "
            "flag a problem. The Breusch-Pagan test gives chi-square = 13.9 with 1 degree of freedom. If the spread "
            "were truly even, a chi-square this big or bigger would turn up in fewer than 1 in 1000 studies "
            "(p = 0.0002). So the spread changes with the number of customers. Three further checks flag too: "
            "Goldfeld-Quandt (p = 0.049), White's specification test (p = 0.006) and Rainbow (p = 0.020). White's "
            "specification test asks about the form and the spread together. The Breusch-Godfrey, ARCH and OLS-CUSUM tests do not "
            "flag. So there is no clear sign that next-door days are alike, though that does not prove they are "
            "not. The flags point to uneven spread. The Goldfeld-Quandt and Rainbow tests read the days in date "
            "order, so their flags may also mean a change over time. Use robust_errors= for the p-values, and look "
            "at the pictures. The code keeps the row of the Breusch-Godfrey test. In a report, write it like this. \"Residuals showed "
            "uneven spread (Breusch-Pagan test: chi-square = 13.9, df = 1, p = 0.0002).\""
        ),
        references=("durbin1950", "godfrey1978", "engle1982", "hansen1992"),
        terms=("Durbin-Watson statistic", "Breusch-Godfrey test", "CUSUM test"),
        further=(
            "Think of a shop's sales day by day. A hot week brings more customers every day of that week. A model "
            "of sales from customers may miss part of that. Then it guesses too low all week, and too high in the "
            "cold week after.",
            "So its misses come in runs. A miss today says something about the miss tomorrow. That breaks a "
            "promise of the model: that each day brings new, separate information.",
            "When misses come in runs, the data hold less news than the number of days suggests. Ninety days that "
            "come in runs may tell you as much as forty separate ones. The model does not know this. So it is too "
            "sure of its answers.",
        ),
    ),
    Entry(
        keys=("table.show_rows_that_pull_model", 'table.show_rows_that_pull_model show="all measures"'),
        checklist=("O04", "O29"),
        title="Rows that pull the model: leverage, studentised residuals and Cook's distance",
        question="Which rows change my model the most, and should I worry about them?",
        idea=(
            "Some rows change a model more than others. Leverage says how unusual a row's values are in the "
            "columns of using=. A pupil who studied far more than the others has high leverage. A studentised "
            "residual says how far a row lies from the model, in wobbles of its residual (chapter 3). It comes "
            "from a model fitted without that row, so a far-out row cannot hide itself. Cook's distance joins the "
            "two. It says how much all the effects together would move if the row were left out. A row needs "
            "both unusual values and a big residual to pull hard. show_rows_that_pull_model lists the rows with a "
            "Cook's distance above 4 divided by the number of rows, the biggest first. That cut-off is a rule of "
            "thumb, not a test. Above 1, a row pulls very strongly. A row that pulls is a row to look at, not a row "
            "to drop. Check it for a typing mistake first. If it is real, fit the model with and without it, and "
            "report both. show=\"all measures\" adds three more measures for every row. DFBETAS says how far each "
            "effect would move without the row. DFFITS says the same of the row's own predicted value. The "
            "covariance ratio says whether the row makes the wobbles of the effects smaller or bigger."
        ),
        use_when=(
            "You want to know if a few rows decide the answer of a model.",
            "You want to find typing mistakes that matter.",
            "The model comes from table.explain, with or without grouped_by=.",
            "You want to know which effect a row moves, not only the model as a whole: use show=\"all measures\".",
        ),
        not_when=(
            "You want to drop rows to get a nicer answer. Do not; report the model with all rows, and use "
            "giving_outliers_less_weight= on table.explain if needed (chapter 8).",
            "You look for strange values in one column, with no model. Use table.show_rows_with_outliers "
            "(chapter 1).",
            "You want the whole set of checks. Use table.check_model_of (this chapter).",
        ),
        code=("help:table.show_rows_that_pull_model", 'underneath:table.show_rows_that_pull_model show="all measures"'),
        reading=(
            "The model is marks from hours and breakfast, on 180 rows. The cut-off is 4 divided by 180, or 0.0222. "
            "12 rows lie above it, and the ten biggest are shown. Row 47 pulls most. That pupil studied 2.40 hours "
            "and scored 68, far above the model's guess. Its studentised residual is 3.06, and its Cook's distance "
            "0.0459. Row 68 has the highest leverage of all rows, 0.0582. That pupil studied 12.3 hours, more than anyone else "
            "in the list. But it lies close to the model, with a studentised residual of 1.41. The average leverage "
            "is 0.0167. No row has a Cook's distance near 1, so no row pulls very strongly. The row numbers count "
            "from 0, as in Python. The method line names the statsmodels call and the R functions that agree. "
            "In a report, write it like this. \"No row had a large influence on the model (largest Cook's distance 0.046, row "
            "47).\" The second code models marks from hours and sleep, on 161 rows with 3 effects, counting the intercept. 17 rows move "
            "at least one effect by more than 2 divided by the square root of 161, or 0.158. 9 rows move their "
            "own prediction by more than 0.273. 16 rows have a covariance ratio further from 1 than 0.0559. These "
            "cut-offs come from Belsley, Kuh and Welsch, and they flag rows to look at."
        ),
        references=("cook1977", "hoaglin1978", "bollen1990", "belsley1980"),
        terms=("leverage", "studentised residual", "Cook's distance", "DFBETAS", "DFFITS", "covariance ratio"),
        further=(
            "Imagine a seesaw with a line of children on it. A child far from the middle moves the seesaw more "
            "than a child near the middle. That is leverage: being far out in the columns the model uses.",
            "But a child far out tips the seesaw much more if they are also heavy. A row far out only moves the model if it "
            "also lies far from the line. Then the line bends towards it.",
            "Cook's distance puts both together. It asks: if I took this one row away, how much would the answer "
            "change? A big change means the answer leans on that one row.",
            "Such a row may be a typing mistake. Or it may be the most interesting row you have. Either way, look "
            "at it. Never remove it just because it is in the way.",
            "You can also ask a narrower question. Which effect would this row move? A row may shift the effect of "
            "hours a lot and leave sleep alone.",
        ),
    ),
    # ---------------------------------------------------------------- comparing models
    Entry(
        keys=("table.compare_models",),
        checklist=("O09",),
        title="Does a column help: nested models, the F test and the likelihood-ratio test",
        question="Does a bigger model explain the outcome better than a smaller one?",
        idea=(
            "Does breakfast add anything once hours are in the model? compare_models fits two models on the same "
            "rows. The bigger one, against=, holds every column of the smaller one, using=, and more. Such models "
            "are nested. For a number outcome, the F test asks if the extra columns explain more than chance would. "
            "For yes or no and for most counts, the likelihood-ratio test asks the same. It compares how likely "
            "the data are under each model. Both models use the rows with a value in every column of either. Otherwise "
            "they would not be compared on the same data. The printout also gives AIC and BIC for each model. "
            "Smaller is better for both. With 8 rows or more, BIC takes more off for each value estimated, so it "
            "leans towards smaller models. An AIC difference under 2 means the two fit about equally well. Mixed "
            "models are usually fitted in another way (chapter 12). With grouped_by=, both are fitted again by "
            "maximum likelihood first, as R does. Decide which columns to test before "
            "you look at the data. Whether two effects of one model are the same size is the next entry."
        ),
        use_when=(
            "One model holds every column of the other, and more.",
            "You want one test for the extra columns together.",
            "You chose the columns to test before you looked at the data.",
        ),
        not_when=(
            "Neither model holds every column of the other. Use test_method=\"j\" or \"cox\" (this chapter).",
            "You have three models or more to rank. Give using= a list of models (this chapter).",
            "You want to know how well a model predicts new rows. Use check_on_left_out_rows=True (this "
            "chapter).",
            "You want a test for each column of one model. Use table_of_tests= on table.explain (chapter 8).",
        ),
        code=("help:table.compare_models",),
        reading=(
            "The first part compares marks from hours with marks from hours and breakfast, on 180 rows. The bigger "
            "model has the lower AIC, 1292 against 1296, a difference of 3.72. The F test gives F = 5.72, with 1 and "
            "177 degrees of freedom. If breakfast truly did not help, an F this big or bigger would turn up in about "
            "2 studies of 100 (p = 0.018). The second part asks the same for passing. The likelihood-ratio test "
            "gives chi-square = 1.34 with 1 degree of freedom. If breakfast truly did not help, a chi-square this "
            "big or bigger would turn up in about 25 studies of 100 (p = 0.246). Here the smaller model has the "
            "lower AIC, by 0.656. The third part gives each school its own level. The test gives chi-square = 7.26 "
            "(p = 0.007), so breakfast helps more clearly once schools are allowed for. In a report, write it like this. "
            "\"Adding breakfast to hours improved the model of marks (F = 5.72, df = 1 and 177, p = 0.018).\""
        ),
        references=("wilks1938", "schwarz1978", "burnham2002", "pinheiro2000"),
        terms=("nested models", "likelihood-ratio test", "BIC"),
        further=(
            "Think of two recipes for guessing a pupil's mark. The short one uses only hours of study. The long one "
            "uses hours and breakfast. The long recipe holds the whole short one, plus one more step.",
            "On these pupils, the long recipe will always guess at least a little better, even if breakfast does nothing. Any extra step "
            "can soak up some luck in the data.",
            "So the question is not whether it guesses better. The question is whether it guesses better by more "
            "than luck would give. The test answers that.",
            "AIC and BIC answer a cousin of the question. They give each recipe a score for how well it fits, then "
            "take points off for each step. A recipe must earn its extra steps.",
        ),
    ),
    # ---------------------------------------------------------------- book gaps, batch E2: O21 (linear hypotheses)
    Entry(
        keys=("table.explain test_whether=",),
        checklist=("O21",),
        title="Are two effects the same size: tests of linear hypotheses",
        question="In one model, does a step in one column count as much as a step in another?",
        idea=(
            "Say a model explains the prestige of 45 jobs from income and education. Both are percentages of the men in the "
            "job. Does a percent count the same in both? test_whether=\"income = education\" tests that equation. Textbooks "
            "call such an equation a linear hypothesis. The names are those of the \"term\" column of table.explain, such as "
            "\"class (green)\" for a group. The intercept is \"(intercept)\". An interaction is written with spaces, as in "
            "\"hours : sleep\". A number is read as a value, never as a column name, as in \"hours = 2\". A list, such as "
            "[\"income = 0\", \"education = 0\"], tests the equations together. For a model of numbers, statsmodels gives an F "
            "test, as R car's linearHypothesis() does. With ordinary errors, that equals comparing the model with a fit "
            "that shares one effect. For yes or no, counts and positive numbers it gives a Wald chi-square test, on the "
            "model's own scale, such as log-odds. A Wald test uses the effects and their wobbles from one fit; it is not a "
            "likelihood-ratio test. With robust_errors=, the F test is such a one-fit test too. With cluster-robust errors "
            "(chapter 8), statsmodels compares F with the number of groups less 1. R uses the rows less the effects, so its "
            "p-value is smaller. With few groups, statsmodels' choice is safer. A large p-value never shows that the effects "
            "are equal. Choose the equations before you look at the data."
        ),
        use_when=(
            "You want to know if two effects of one model are the same size, and their columns share a unit.",
            "You want to test an effect against a value known beforehand, such as 1.",
            "You want one test of several effects together.",
            "The model comes from table.explain, for numbers, yes or no, counts or positive numbers.",
        ),
        not_when=(
            "The model has grouped_by=. test_whether= stops; use robust_errors= with the group column instead "
            "(chapter 8).",
            "The two columns are in different units, such as hours and pounds. Equal effects then mean little; "
            "compare effects per standard deviation with show=\"standardised effects\" (chapter 8).",
            "You want to know if extra columns help the model. Use table.compare_models (this chapter); for least "
            "squares, a list of \"... = 0\" equations gives the same F.",
        ),
        code=("case:table.explain|Duncan, as the book reads it from R: are the effects of income and education the "
              "same size, with and without the two occupations that pull the model most",),
        reading=(
            "The code reads \"Duncan\" from R: 45 US jobs, 1950. Income is the percent of men earning 3500 dollars or more; "
            "education, the percent with high school. The effects are 0.599 for income and 0.546 for education. The test "
            "gives F = 0.0682, with 1 and 42 degrees of freedom. If the effects were truly equal, a gap this big or bigger "
            "would turn up in about 80 studies of 100 (p = 0.795). The data cannot tell them apart. Three jobs pass the "
            "pull cut-off: the minister (Cook's distance 0.566), the conductor (0.224) and the reporter (0.0990). As a "
            "check, the code drops the first two, as Fox and Weisberg do. The effects become 0.867 and 0.332, and F = 6.51. "
            "A gap this big or bigger would turn up in about 1 study of 100 (p = 0.015). But the two were picked "
            "after fitting, not "
            "for wrong data, so this p-value is too small. Still, the answer rests on two jobs. On the school table, "
            "test_whether=\"hours = sleep\" with robust_errors=\"school\" gives F = 0.313, with 1 and 11 degrees of freedom (p "
            "= 0.587). R uses 158 degrees of freedom (p = 0.577). Twelve schools are few "
            "for these errors (chapter 8). In a report, write: \"The effects of income and education did not differ clearly "
            "(F = 0.0682; df 1 and 42; p = 0.795). The answer rested on two jobs.\""
        ),
        references=("fox2019", "cameron2015"),
        terms=("linear hypothesis", "Wald chi-square test"),
        further=(
            "Picture a model as a machine with two dials, one for income and one for education. Each effect says how "
            "far the guess moves when you turn one dial by one step.",
            "The usual tests ask whether each dial does anything at all. A test of an equation asks something else. "
            "Do both dials move the guess by the same amount?",
            "For a plain model of numbers, the answer is the same as fitting again with one shared dial. Then it asks "
            "how much worse the guesses get.",
            "If the shared dial does almost as well, the data cannot tell the two dials apart. That is not proof that "
            "they are the same.",
        ),
    ),
    Entry(
        keys=("table.compare_models effects=",),
        checklist=(),
        title="Comparing models of grouped rows for the whole population: the generalised score test",
        question="Does a column help a model whose effects are averages over all the groups?",
        idea=(
            "Pupils of one school are alike in ways the columns do not show. So they are not independent rows. "
            "Chapter 12 gives two kinds of model for such groups. One gives each school its own starting level. "
            "The other, chosen with effects=\"for the whole population\", gives effects averaged over all the "
            "schools. It is fitted by a method called GEE, short for generalised estimating equations. GEE has no "
            "likelihood, so there is no AIC, no BIC and no likelihood-ratio test. compare_models then uses the "
            "generalised score test. It fits only the smaller model. Then it asks how hard the extra column would "
            "pull on that fit if it were let in. The test uses errors that allow the rows of one school to be "
            "alike, as robust_errors= does (chapter 8). It works only for nested models. With few groups, such "
            "as 12 schools, its p-values are only rough, so read them with care."
        ),
        use_when=(
            "The rows come in groups, such as pupils in schools.",
            "You want effects averaged over the whole population, not for a typical group.",
            "One model holds every column of the other, and more.",
        ),
        not_when=(
            "You want the effect for a typical school. Use grouped_by= without effects= (this chapter, and "
            "chapter 12).",
            "The rows are independent. Use table.compare_models without grouped_by= (this chapter).",
            "Neither model holds every column of the other. Fit both with table.explain and effects= (chapter 12), "
            "and compare them by subject knowledge.",
        ),
        code=("underneath:table.compare_models effects=",),
        reading=(
            "Both models are fitted on the 180 rows, in groups by school. The using= model has hours, and the "
            "against= model adds breakfast. The printout says there is no AIC or BIC, because GEE has no "
            "likelihood. The generalised score test gives chi-square = 6.75 with 1 degree of freedom. If breakfast "
            "truly did not help, a chi-square this big or bigger would turn up in about 1 study of 100 (p = 0.009). "
            "So breakfast helps the model, with the rows of each school allowed to be alike. The answer is close to "
            "the one for the model with each school's own level, in entry 8. The method line names the "
            "R call that fits the same models, and the statsmodels test. The last line keeps the row of the test. "
            "In a report, write it like this. \"Breakfast improved the population-averaged model of marks (generalised score "
            "test: chi-square = 6.75, df = 1, p = 0.009).\""
        ),
        references=("boos1992", "guo2005"),
        terms=("generalised score test",),
        further=(
            "Pupils of the same school share teachers, rooms and friends. So their marks are more alike than the "
            "marks of pupils from different schools. Ten pupils from one school tell you less than ten pupils "
            "from ten schools.",
            "A model can allow for this in two ways. It can give each school its own level. Or it can leave the "
            "levels out, and only make its errors honest about the likeness.",
            "The second way gives effects for all pupils taken together. It has no single number for how well it "
            "fits, so the usual tests that need one do not work. The score test needs only the smaller model. It "
            "asks how much that model would like to change if breakfast were let in.",
        ),
    ),
    Entry(
        keys=('table.compare_models test_method="j"', 'table.compare_models test_method="cox"'),
        checklist=(),
        title="Two models with different columns: the J test and the Cox test",
        question="Which of two models with different columns fits better?",
        idea=(
            "Sometimes neither model holds the other's columns. Do marks follow hours, or sleep? Such models are "
            "not nested, so the F test does not apply. The J test adds the fitted values of one model to the other "
            "model. If they help, the other model misses something the first one has. The Cox test asks the same "
            "question in another way, from the likelihood of each model. Each test runs both ways, so there are "
            "two answers. Say the guesses of model B help model A, but A's guesses do not help B. Then the data "
            "prefer model B. If both help, neither model is enough on its own. If neither does, the data cannot "
            "choose. AIC gives a simpler answer for models of the same outcome on the same rows: lower fits better. But it gives no p-value. These tests are for "
            "number outcomes fitted by least squares. They compare two models that you chose beforehand. They are "
            "not a way to search through many."
        ),
        use_when=(
            "Two models explain the same outcome with different columns.",
            "Neither model holds every column of the other.",
            "The outcome is a number and the models are fitted by least squares.",
        ),
        not_when=(
            "One model holds every column of the other. Use table.compare_models without test_method= (this "
            "chapter).",
            "You have many models to rank. Give using= a list of models for an AIC table (this chapter).",
            "The outcome is yes or no or a count. Compare the AIC of the two models with table.compare_models and "
            "using= a list (this chapter).",
        ),
        code=('underneath:table.compare_models test_method="j"', 'underneath:table.compare_models test_method="cox"'),
        reading=(
            "Both parts compare marks from hours with marks from sleep. 19 rows have an empty cell, so 161 rows are "
            "used. The hours model has the lower AIC, by 65.9. The J test asks first if the sleep model adds to the "
            "hours model. It gives t = 3.12. If the hours model were enough, a t this big or bigger would turn up in "
            "about 2 studies of 1000 (p = 0.002). The other way round gives t = 9.72 (p < 0.0001). Both p-values "
            "are small. So neither model is enough on its own: marks go with both hours and sleep. A model with "
            "both columns is the next step. The Cox test, in the second part, agrees: both of its p-values are "
            "below 0.0001. The last lines of each part keep the two test rows. In a report, write it like this. \"J tests "
            "rejected both models (sleep added to hours: t = 3.12, p = 0.002; hours added to sleep: "
            "t = 9.72, p < 0.0001).\""
        ),
        references=("davidson1981", "pesaran1974"),
        terms=("non-nested models", "J test", "Cox test"),
        further=(
            "Two friends each have a rule for guessing marks. One uses hours of study. The other uses hours of "
            "sleep. Neither rule is part of the other, so you cannot simply ask if one adds a step.",
            "Instead, you let each rule borrow the other's guesses. If the hours rule gets better with the sleep "
            "rule's guesses, it was missing something. Then you try it the other way round.",
            "If each rule helps the other, both are missing something. The answer is often a rule that uses "
            "both. If neither helps the other, the data are not strong enough to choose.",
        ),
    ),
    Entry(
        keys=('table.explain show="how well it fits"',),
        checklist=("O08",),
        title="How well a whole model fits: R squared, adjusted R squared, AIC and BIC",
        question="How well does my model fit the data as a whole?",
        idea=(
            "Several numbers say how well a whole model fits. R squared is the share of the differences in the "
            "outcome that the model explains (chapter 7). It never falls when a column is added, even a useless "
            "one. Adjusted R squared takes a little off for each column, so it can fall (chapter 8). The F test of "
            "the model as a whole asks if any column matters at all. AIC and BIC come from the log-likelihood "
            "(chapter 2), with a cost for each value estimated. They mean nothing on their own. Only differences "
            "between models of the same outcome, on the same rows, count. show=\"how well it fits\" gives these numbers as a table of their "
            "own, one row per measure. The effects stay in the usual table of table.explain. A high R squared does "
            "not show that the model is right. Check it with check_model_of too. A low R squared does not make the "
            "effects wrong either. Marks have many causes, and a model of a few columns explains only part of them."
        ),
        use_when=(
            "You want the fit measures of one model in a table, to report or to compare.",
            "You want R squared, adjusted R squared, AIC and BIC together.",
            "The model is fitted with table.explain.",
        ),
        not_when=(
            "You want to know if one column helps. Use table.compare_models (this chapter).",
            "You want to know how well the model predicts new rows. Use check_on_left_out_rows=True on "
            "table.compare_models (this chapter).",
            "You want Stein's shrunken R squared, a guess of the R squared in new rows. simplydata does not give "
            "it; check_on_left_out_rows=True on table.compare_models measures how well the model predicts new rows directly (this chapter).",
            "You want to know if the model keeps its promises. A good fit does not show that; use "
            "table.check_model_of (this chapter).",
        ),
        code=('underneath:table.explain show="how well it fits"',),
        reading=(
            "The model explains marks from hours and breakfast, on 180 rows. Each extra hour goes with 2.82 more "
            "marks (95 % CI 2.29 to 3.34). Pupils who eat breakfast score 3.21 higher (95 % CI 0.561 to 5.86). R "
            "squared is 0.403, and the adjusted R squared 0.397. So the model explains about 40 % of the "
            "differences in marks. The model as a whole gives F = 59.8, with 2 and 177 degrees of freedom. If no "
            "column truly mattered, an F this big or bigger would turn up in fewer than 1 in 10,000 studies "
            "(p < 0.0001). AIC is 1292 and BIC 1305. These numbers mean something only next to another model of "
            "the same rows. The last line is a reminder: a link does not show a cause. The code shows the printout; "
            "the table it gives back holds one row per measure. In a report, write it like this. \"Hours and breakfast "
            "explained 40 % of the variation in marks (R squared = 0.403, adjusted 0.397).\""
        ),
        references=("akaike1974", "schwarz1978", "burnham2002"),
        terms=(),
        further=(
            "Suppose you must guess the mark of each pupil. With no information, your best guess is the average "
            "mark. You will be off by a fair amount for most pupils.",
            "Now you may use hours and breakfast. Your guesses get closer. R squared says how much of the old "
            "error is gone. A value of 0.4 means four tenths of it.",
            "Adding any column, even shoe size, makes the guesses a tiny bit closer on these pupils. That is luck, "
            "not knowledge. Adjusted R squared, AIC and BIC charge a price for each column, so luck alone wins "
            "less often.",
        ),
    ),
    Entry(
        keys=("table.compare_models using=[[...], [...]]",),
        checklist=("O10",),
        title="Ranking several models: AIC, AICc and Akaike weights",
        question="Which of several candidate models do the data support best?",
        idea=(
            "With three or more candidate models, tests of pairs get messy. Instead, rank them all by AIC. Give "
            "using= a list of models, each a list of columns. compare_models fits each one on the same rows. With "
            "few rows for each value estimated, AIC leans towards models that are too big. AICc corrects this. "
            "simplydata uses it when there are fewer than 40 rows per value estimated. The difference is each "
            "model's AIC minus the best one's. Under 2, the two fit about equally well. Above about 10, the worse "
            "one has very little support. The Akaike weight turns the differences into shares that add up to 1. It "
            "says how strongly the data favour each model among these. It is not the chance that a model is true. "
            "The true model may not be in the list at all. Choose the list from what you know before you look at "
            "the data. Adding or dropping one column at a time, model after model, is stepwise selection. The last "
            "entry of this chapter explains its dangers."
        ),
        use_when=(
            "You have a few candidate models, chosen from subject knowledge.",
            "The models explain the same outcome, on the same rows.",
            "You want to rank them, not to test one against another.",
        ),
        not_when=(
            "You want a p-value for one extra column. Use table.compare_models with against= (this chapter).",
            "You want the data to search through many columns. Use table.find_columns_that_predict, and treat the "
            "answer as a lead only (this chapter).",
            "The models use outcome=\"counts (overdispersed)\", which has no AIC. Use outcome=\"counts that vary a "
            "lot\" instead (chapter 10).",
        ),
        code=("underneath:table.compare_models using=[[...], [...]]",),
        reading=(
            "Two models of marks are compared on the same 180 rows. The larger has 4 values estimated, so there are "
            "at least 40 rows per value. So the printout uses plain AIC, not AICc. The model with "
            "hours and breakfast comes first, with AIC 1292. Its weight is 0.87. The model with hours alone has AIC "
            "1296, a difference of 3.72, and a weight of 0.13. So the data favour the model with breakfast, but "
            "not overwhelmingly. The printout reminds you that a weight is not the chance that a model is true. It "
            "also points to compare_models with against= for a test of the two. The last line of the code keeps "
            "the row of the model with hours alone. In a report, write it like this. \"Of the two candidate models, the one "
            "with hours and breakfast had the lower AIC (difference 3.72; Akaike weight 0.87).\""
        ),
        references=("burnham2002", "hurvich1989", "akaike1974"),
        terms=("AICc", "Akaike weight"),
        further=(
            "Picture a race between a few runners. AIC gives each model a time. The lowest time wins, but small "
            "gaps between times mean little.",
            "The Akaike weight turns the times into shares of support. If one model gets 0.87, the data back it "
            "more than the others in this race.",
            "But the race only has the runners you entered. A better model you never thought of is not in it. So "
            "a high weight means best of these, not true.",
            "With few rows, AIC tends to like big models too much. AICc is a version made for small samples. It "
            "charges a higher price for each extra value.",
        ),
    ),
    Entry(
        keys=('table.explain interval_by="profile"', 'table.explain p_value_by="likelihood ratio"'),
        checklist=("O11", "O17"),
        title="Better intervals and tests for yes-or-no models: profile likelihood and likelihood-ratio tests",
        question="Can I trust the intervals and p-values of a model for a yes-or-no outcome?",
        idea=(
            "A model for a yes-or-no outcome, such as passing a test, gives odds ratios (chapter 6). Chapter 10 "
            "explains these models. By default their intervals and p-values come from the Wald method. It takes "
            "the effect plus or minus about two wobbles (chapter 3). That assumes a bell-shaped likelihood around the "
            "effect. With few rows, or an effect far from 1, the shape can be lopsided. interval_by=\"profile\" follows "
            "the real shape instead. It moves the effect away from its best value until the fit gets clearly "
            "worse. The values where that happens are the ends of the interval. p_value_by=\"likelihood ratio\" "
            "leaves out each column in turn and compares the fit, as R drop1() does. With many rows, both methods "
            "agree with the Wald method. When they disagree, trust the likelihood. The printout also gives three "
            "kinds of pseudo R squared. They measure different things, and none is a share of the variance explained, "
            "as R squared is."
        ),
        use_when=(
            "The outcome is yes or no, or a count.",
            "The sample is small, or some effects are far from 1.",
            "You want p-values that agree with the likelihood-ratio test of compare_models.",
        ),
        not_when=(
            "The outcome is a number fitted by least squares. Its usual intervals are already exact when the "
            "residuals are bell-shaped; use table.explain (chapter 8).",
            "The model has grouped_by=. Compare the models with table.compare_models instead (this chapter).",
            "Some effect has no finite best value, because a column splits yes from no perfectly. Then no interval "
            "works well; see outcome=\"yes or no\" on table.explain (chapter 10).",
        ),
        code=('underneath:table.explain interval_by="profile"',
              'underneath:table.explain p_value_by="likelihood ratio"'),
        reading=(
            "The first part explains passing from hours alone, on 180 rows. Each extra hour multiplies the odds of "
            "passing by 1.65. Its profile-likelihood interval runs from 1.40 to 1.98. The printout says how it is "
            "made: from the values whose log-likelihood is within 1.92 of the best. The p-values of this part are "
            "still Wald z-tests. The second part explains passing from hours and breakfast, on 180 rows. Each extra "
            "hour multiplies the odds of passing by 1.66 (95 % CI 1.40 to 1.98). The likelihood-ratio test gives p < "
            "0.0001. Breakfast multiplies the odds by 1.52 (95 % CI 0.747 to 3.07). If breakfast truly made no "
            "difference, a gap this big or bigger would turn up in about 25 studies of 100 (p = 0.246). The intervals "
            "of this part are Wald intervals, as the method line says. McFadden's pseudo R squared is 0.192, "
            "Nagelkerke's 0.310 and Tjur's 0.243. Of the pupils, 43 % passed, so an odds ratio is not a risk ratio "
            "here. In a report, write it like this. \"Each extra hour of study multiplied the odds of passing by 1.66 (95 % Wald CI 1.40 "
            "to 1.98).\""
        ),
        references=("venzon1988", "mcfadden1974", "nagelkerke1991", "tjur2009"),
        terms=("Wald interval", "profile-likelihood interval", "pseudo R squared"),
        further=(
            "Think of the effect as a dial. At one setting the model fits the data best. Turn the dial a little, "
            "and the fit gets a little worse. Turn it far, and the fit gets much worse.",
            "An interval is the range of settings that still fit well enough. The quick method guesses that range "
            "from how sharp the best point is. It assumes the fit gets worse at the same speed on both sides.",
            "Often that is close enough. But with few rows, the fit can fall away fast on one side and slowly on "
            "the other. The profile method turns the dial both ways and watches. So its range follows the real "
            "shape, not a guess.",
        ),
    ),
    # ---------------------------------------------------------------- choosing models
    Entry(
        keys=("table.compare_models check_on_left_out_rows=True",),
        checklist=("O14",),
        title="Checking a model on rows it did not see: k-fold cross-validation",
        question="How well does my model predict rows it was not fitted to?",
        idea=(
            "A model usually fits its own rows better than new rows. It has partly learned their noise: the chance "
            "ups and downs that any sample has. This is overfitting. It grows with the number of columns for each "
            "row. Cross-validation measures how well a model predicts rows it did not see. "
            "check_on_left_out_rows=True splits the rows into 10 parts at random. Each part is left out once. The "
            "model is fitted on the other nine parts and predicts the part left out. The average squared error on "
            "the left-out rows says how well the model predicts. simplydata also prints the error on the rows the "
            "model was fitted to. The gap between the two shows how much the model flatters itself. with_seed= "
            "fixes the random split, so the answer repeats. Another seed gives a slightly different answer. For "
            "a fair test of a final model, new data from another study are better still. If the columns were chosen "
            "with the same data, repeat the choosing inside each part. Otherwise the check flatters too."
        ),
        use_when=(
            "You want to know how well a model will predict new rows.",
            "You compare models by how well they predict, not by p-values.",
            "There are 20 rows or more, each a separate person or thing.",
        ),
        not_when=(
            "The rows come in groups, such as pupils in schools, and you will predict new schools. Rows of one "
            "school would sit on both sides of the split; grouped_by= is refused here, see chapter 12.",
            "The rows are in time order and you want to forecast. Use table.compare_forecasts_for (chapter 18).",
            "You want a test of one extra column. Use table.compare_models with against= (this chapter).",
        ),
        code=("underneath:table.compare_models check_on_left_out_rows=True",),
        reading=(
            "The code checks one model, marks from hours, on 180 rows. The rows are split into 10 parts, with "
            "with_seed=1. Mean squared error is the average squared distance between a mark and its prediction. Lower "
            "is better. On the left-out rows it is 78.0. Each fit used only nine tenths of the rows, which makes "
            "that a little too big. So the printout also gives a bias-corrected value, 77.9. On the rows the model "
            "was fitted to, it is 75.9. The gap between 78.0 and 75.9 is small. So this model of one "
            "column hardly flatters itself. A model with many columns and few rows would show a bigger gap. Another "
            "seed would give slightly different numbers. The split is by pupil, so this measures prediction for new "
            "pupils of the same 12 schools. To compare models, give using= a list of models as well. They "
            "then share the same split. The method line names the R call, and says that cv.glm's own default leaves "
            "out one row at a time. In a report, write it like this. \"In 10-fold cross-validation, the mean squared error was 78.0 "
            "on left-out rows and 75.9 on the rows used for fitting.\""
        ),
        references=("breiman1992", "hastie2009", "babyak2004", "davison1997"),
        terms=("overfitting", "cross-validation"),
        further=(
            "A pupil who learns the answers to last year's test by heart may score well on it. But give a new "
            "test, and the score drops. The pupil learned the paper, not the subject.",
            "A model can do the same. It can fit the little accidents of its own rows. Then it looks better on "
            "those rows than it will on new ones.",
            "The fair test is to hide some rows, fit the model on the rest, and guess the hidden ones. Doing this "
            "ten times, with a different tenth hidden each time, uses every row once as a test.",
        ),
    ),
    Entry(
        keys=("table.find_columns_that_predict",),
        checklist=("L09", "L10"),
        title="Letting the data choose columns, with care: the lasso and the elastic net",
        question="Which of many columns help to predict the outcome?",
        idea=(
            "Sometimes there are many columns and no clear idea which matter. An old way is stepwise selection. It "
            "adds or drops columns one at a time, by their p-values or their AIC. Its p-values come out too small and its "
            "effects too big. The columns it keeps often change with a new sample. The lasso is a better tool for "
            "prediction, though the columns it keeps can also change with a new sample. It "
            "fits all the columns at once, but adds a penalty for big effects. The penalty pushes weak effects to "
            "exactly 0, which drops those columns. Cross-validation chooses the size of the penalty. simplydata "
            "takes the largest penalty whose error is within one wobble of the best error, so fewer columns stay. "
            "test_method=\"elastic net\" mixes the lasso with ridge regression, which shrinks effects without "
            "dropping them. It suits columns that are linked. The effects are shrunk towards 0, and there are no "
            "p-values. Treat the chosen columns as ideas to test in new data, not as findings. Choosing columns "
            "from subject knowledge, before you look, is better still."
        ),
        use_when=(
            "You want to predict, and you have many columns.",
            "You have no strong prior idea which columns matter.",
            "You will check the chosen columns in new data.",
            "There are 20 rows or more.",
        ),
        not_when=(
            "You want to test whether a column you chose beforehand matters. Use table.compare_models (this "
            "chapter).",
            "You want effects with p-values and intervals for a report. Fit the model you planned with "
            "table.explain (chapter 8).",
            "You must repeat a stepwise selection by AIC. Use test_method=\"step by step\" (this chapter), and "
            "read its warning.",
        ),
        code=("help:table.find_columns_that_predict",),
        reading=(
            "The first part chooses columns for marks from hours, sleep, breakfast and class. 19 rows have an empty "
            "cell, so 161 rows are used. Breakfast and class become 0/1 columns, so there are 5 to choose from. The "
            "lasso keeps 2: hours, with an effect of 2.07, and sleep, with 0.603. Both are shrunk towards 0. It leaves "
            "out breakfast and the two class columns, though chapter 8 found breakfast linked with marks. The lasso "
            "asks what helps to predict, not what is linked. Cross-validation tried 65 penalties. The best one, "
            "0.0281, has the smallest error on left-out rows, 73.9. The chosen one, 1.68, is the largest whose "
            "error, 81.3, lies within one wobble of that. So the simpler choice costs a little accuracy. There are "
            "no p-values, and the printout says "
            "why. The second part does the same for passing. It keeps hours and sleep again, as odds ratios of 1.31 "
            "and 1.16. In a report, write it like this. \"The lasso, with its penalty chosen by 10-fold "
            "cross-validation, kept hours and sleep; these were not tested further.\""
        ),
        references=("tibshirani1996", "hoerl1970", "whittingham2006", "hastie2009"),
        terms=("stepwise selection", "lasso", "penalty", "elastic net", "ridge regression"),
        further=(
            "Say you have twenty columns and want to know which ones predict marks. You could try them all and keep "
            "those with small p-values. But with twenty tries, some will look good by luck alone. And the ones you "
            "keep will look stronger than they really are.",
            "The lasso works in a different way. It fits all columns together, but it is stingy. Every bit of "
            "effect has a cost. A column must earn its place by helping a lot, or its effect is set to zero.",
            "How stingy should it be? The method tries many levels and checks each one on hidden rows. Then it "
            "picks a level that predicts well with few columns.",
            "Even so, the chosen columns are a guess about this sample. Check them in new data before you believe "
            "them.",
        ),
    ),
    Entry(
        keys=('table.find_columns_that_predict test_method="step by step"',),
        checklist=("L11",),
        title="Choosing columns one step at a time: stepwise selection by AIC",
        question="Which columns would a search keep, if it took out or put back one column at a time?",
        idea=(
            "Stepwise selection is the old way of choosing columns, named in the entry above. "
            "test_method=\"step by step\" runs it as R's step() does. It starts from the model with every using= "
            "column. At each step it tries taking out each column in turn. It also tries putting back each column "
            "taken out before. It makes the one change that lowers the AIC most. AIC is a score for a fit, with a "
            "cost for each value estimated, and lower is better (chapter 2). The search stops when no change "
            "lowers the AIC. Rows with an empty cell in any of the columns are left out before the search. So "
            "every model is fitted on the same rows. A text column goes in or out as one term, with all its "
            "groups. The printout shows each step, and then the model that is left. Its effects and p-values look "
            "like those of any model, but they cannot be read the same way. The same data chose the columns. So the p-values come out "
            "too small, the intervals too narrow, and the effects too far from 0. The columns kept can also change "
            "a lot with a small change in the data. The lasso, the default, is the steadier choice."
        ),
        use_when=(
            "You must repeat a published analysis that used stepwise selection, and say how it was done.",
            "You want a first look at which columns a search keeps, to test later in new data.",
            "There are many more rows than columns, and the rows are independent.",
        ),
        not_when=(
            "You want a steadier choice of columns for prediction. Use the lasso: table.find_columns_that_predict "
            "without test_method= (this chapter).",
            "You want to compare a few models you chose beforehand. Use table.compare_models with using= a short "
            "list of models (this chapter).",
            "You want effects with p-values and intervals for a report. Fit the model you planned with "
            "table.explain (chapter 8).",
        ),
        code=("case:table.find_columns_that_predict|swiss, as the book reads it from R: which social measures "
              "predict fertility (1888), step by step from all five by AIC",),
        reading=(
            "The code reads \"swiss\" from R: 47 French-speaking provinces of Switzerland in about 1888. It predicts "
            "a measure of fertility from five social measures. No cell is empty, so all 47 rows are used. The search "
            "starts from all five columns, with an AIC of 190.69. This is the AIC that R's step() uses. It differs "
            "from AIC() by the same amount for every model, so only the differences matter. Step 1 takes out "
            "Examination, and the AIC falls to 189.86. No other step lowers it, so the search stops. Four columns "
            "are kept. Examination has no effect in the table, because the search left it out. Its \"kept\" cell is "
            "False. That does not show that it does not matter. The AIC fell by only 0.83, under 2. So the two "
            "models fit about equally well (entry 13). This is the unstable choice the idea warns about. Education "
            "has an effect of -0.980. So fertility was about 1 point lower for each extra percent of young men "
            "schooled beyond primary school, with the other columns fixed. Infant.Mortality has an effect of 1.08. "
            "As the warning says, their p-values are too small, because the same data chose the columns. The last "
            "line repeats four numbers with all their digits. In a report, write: \"Stepwise selection by AIC "
            "dropped Examination and kept the other four columns. Its p-values are not given, because the data chose "
            "the columns.\""
        ),
        references=("venables2002", "whittingham2006", "harrell2015", "austin2004"),
        further=(
            "Picture a coach who picks a team from a squad of ten. The coach tries the team with one player left "
            "out, then another. Whoever helps least is dropped. A player left out may also be brought back. The "
            "coach stops when every change makes the team worse.",
            "That is how a step-by-step search picks columns. It is easy to follow. But it has a catch.",
            "The coach watched only one season. Some players looked good that season by luck. Another season "
            "might give a different team.",
            "Columns are the same. The search keeps those that did well in these rows, partly by luck. So the kept "
            "columns look stronger than they are, and their p-values come out too small.",
            "The fair test is new data. Check the kept columns there before you believe them.",
        ),
    ),
]
