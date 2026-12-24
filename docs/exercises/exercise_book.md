# simplydata Exercise Book

*Practise in any order you like: pick what you need today, skip what you already know, and come back whenever you want. There is no wrong place to start.*

Each exercise asks one plain question about a practice table that comes with simplydata. Start every exercise with `import simplydata as sdata`, and open the table named under **Data**.

- **Starter**: one word, used the right way.
- **Middle**: a short chain of words that answers a real question.
- **Challenge**: a small analysis, from a question to an answer or a figure.

Each chapter goes with the lesson of the same name in the simplydata manual. The answers are not in this book: they are in one Jupyter notebook per chapter, in the folder `answers/`, with the output each answer gives. There is often more than one good answer; if yours gives the same result, it is right.

## Chapter 1. Tables: open one and look at it

With Lesson 9 of the manual. Answers: [answers/chapter_01_tables_open_and_look.ipynb](answers/chapter_01_tables_open_and_look.ipynb)

### 1.1 Starter

How many rows does the weather table have?

**Data:** `sdata.get_example("weather")`

### 1.2 Starter

Show the first 8 rows of the fruit table.

**Data:** `sdata.get_example("fruit")`

### 1.3 Starter

What are the names of the columns in the school table?

**Data:** `sdata.get_example("school")`

### 1.4 Starter

Make your own table of four planets, with their names and their distance from the Sun in millions of kilometres: Mercury 58, Venus 108, Earth 150 and Mars 228. Print it.

**Data:** your own numbers

### 1.5 Middle

Which cities are in the weather table, and how many rows does each city have?

**Data:** `sdata.get_example("weather")`

**Hint:** One word counts how often each different value turns up in a column.

### 1.6 Middle

Which columns of the shop table have empty cells, and how many? Is each column numbers or text?

**Data:** `sdata.get_example("shop")`

**Hint:** One word describes every column at once.

### 1.7 Middle

How many different fruits do the two shops sell, and which are they?

**Data:** `sdata.get_example("fruit")`

**Hint:** First count the different values in the fruit column, then ask for the values themselves.

### 1.8 Middle

The first 12 rows of the weather table are one city's year. Save them as a CSV file, open that file again as a new table, and check that it has 12 rows.

**Data:** `sdata.get_example("weather")`

**Hint:** Keep the first rows, save, then give sdata.table the file name.

### 1.9 Challenge

You are handed the school table for the first time. Write a short first look: how many pupils and how many columns, how many pupils in each school, how many passed and how many did not, and what the last 3 rows look like.

**Data:** `sdata.get_example("school")`

**Hint:** Count the rows and the columns, count each value in two columns, then show the last rows.

### 1.10 Challenge

Which fruit turns up on the most rows of the fruit table? Count the rows for each fruit, then draw the counts as a bar chart with the number written on each bar.

**Data:** `sdata.get_example("fruit")`

**Hint:** Counting gives a new table, and any table can start a chart (Chapter 4 has more on charts).

## Chapter 2. Tables: choose rows and columns, and undo

With Lesson 10 of the manual. Answers: [answers/chapter_02_tables_choose_rows_and_columns.ipynb](answers/chapter_02_tables_choose_rows_and_columns.ipynb)

### 2.1 Starter

Keep only the name, subject and marks columns of the marks table.

**Data:** `sdata.get_example("marks")`

### 2.2 Starter

Keep only the rows of fruit sold at the Market stall. How many rows are left?

**Data:** `sdata.get_example("fruit")`

### 2.3 Starter

Sort the weather table so that the wettest month comes first, and show the top 5 rows.

**Data:** `sdata.get_example("weather")`

### 2.4 Starter

In the fruit table, give the column "count" the new name "number_sold".

**Data:** `sdata.get_example("fruit")`

### 2.5 Middle

Which were the three warmest months in Frostby?

**Data:** `sdata.get_example("weather")`

**Hint:** Keep the city's rows first, then keep the rows with the biggest temperature.

### 2.6 Middle

Keep the Maths rows with marks above 70 and count them. Then take back the last step: how many Maths rows are there in all? Put the step back again, and list every step you took.

**Data:** `sdata.get_example("marks")`

**Hint:** Every change can be taken back, and put back again; one word lists the steps.

### 2.7 Middle

What mark did Chen get in English?

**Data:** `sdata.get_example("marks")`

**Hint:** Keep the one row where both things are true, then read one cell of it.

### 2.8 Middle

Who got the best mark in each subject? Show only the subject, the name and the mark.

**Data:** `sdata.get_example("marks")`

**Hint:** The word that keeps the biggest rows can do it for each group.

### 2.9 Challenge

A summer report. Keep June, July and August (month numbers 6 to 8), leave out Frostby and the two wind columns, and call the temperature column "temp". What was the average summer temperature in each of the two cities left?

**Data:** `sdata.get_example("weather")`

**Hint:** Choose rows by a range of numbers, remove rows and columns, rename, and then find an average for each group (Chapter 4).

### 2.10 Challenge

Do the shops' busiest days also have the most customers? Draw customers against sales as dots, coloured by shop, for the 20 days with the biggest sales, and next to it the same chart for the 20 days with the smallest sales.

**Data:** `sdata.get_example("shop")`

**Hint:** Keep the biggest rows and start a chart; go back to the whole table; keep the smallest rows and start a second chart; then put the two charts side by side.

## Chapter 3. Tables: clean the data and add new columns

With Lesson 11 of the manual. Answers: [answers/chapter_03_tables_clean_and_add_columns.ipynb](answers/chapter_03_tables_clean_and_add_columns.ipynb)

### 3.1 Starter

How many empty cells does each column of the school table have?

**Data:** `sdata.get_example("school")`

### 3.2 Starter

Add a column "price_in_cents" to the fruit table: the price times 100.

**Data:** `sdata.get_example("fruit")`

### 3.3 Starter

Round the hours in the marks table to whole numbers.

**Data:** `sdata.get_example("marks")`

### 3.4 Starter

Write the city names of the weather table in capital letters.

**Data:** `sdata.get_example("weather")`

### 3.5 Middle

Fill the empty cells of "sleep" in the school table with the average sleep, then check that no empty cells are left in that column.

**Data:** `sdata.get_example("school")`

**Hint:** Fill first, then count the empty cells in that one column.

### 3.6 Middle

A messy table: names " ola", "kari " and "Nils", and weights "31.5", "n/a" and "28". Take away the extra spaces, start each name with a capital letter, turn the weights into numbers, and describe the columns.

**Data:** `sdata.table({"name": [" ola", "kari ", "Nils"], "weight": ["31.5", "n/a", "28"]})`

**Hint:** Three cleaning words, one per problem; a weight that is not a number becomes an empty cell.

### 3.7 Middle

Give every test in the marks table a level: "low" below 50, "middle" from 50 to below 70, and "high" from 70. How many tests are at each level?

**Data:** `sdata.get_example("marks")`

**Hint:** Add a group column with two cut points and three names, then count.

### 3.8 Middle

In the shop table, add a column with the name of the weekday of each date, and a column with the sales per customer. Show the first rows.

**Data:** `sdata.get_example("shop")`

**Hint:** One word takes a part of a date; another divides one column by another.

### 3.9 Challenge

On which weekday do the shops sell the most, on average? Answer with a table sorted from the best day to the worst, and a bar chart.

**Data:** `sdata.get_example("shop")`

**Hint:** Add the weekday, find the average sales for each weekday (Chapter 4), sort, and draw bars.

### 3.10 Challenge

Which five children have the biggest total over Maths, Science and English? Make one row per child, add the total and a place (1 for the best), keep the top five and draw their totals as bars.

**Data:** `sdata.get_example("marks")`

**Hint:** Spread the subjects into columns, add a column from a formula, add a rank column, sort, keep the first rows.

## Chapter 4. Tables: summaries, and from a table to a chart

With Lesson 12 of the manual. Answers: [answers/chapter_04_tables_summaries_and_charts.ipynb](answers/chapter_04_tables_summaries_and_charts.ipynb)

### 4.1 Starter

What is the average temperature over the whole weather table?

**Data:** `sdata.get_example("weather")`

### 4.2 Starter

How many pieces of fruit did each shop sell in all?

**Data:** `sdata.get_example("fruit")`

### 4.3 Starter

What is the median mark in each subject?

**Data:** `sdata.get_example("marks")`

### 4.4 Starter

What is the most common number of days absent in the school table?

**Data:** `sdata.get_example("school")`

### 4.5 Middle

Which city had the most rain over the year? List the cities from the wettest to the driest.

**Data:** `sdata.get_example("weather")`

**Hint:** Find a total for each group, then sort the new table.

### 4.6 Middle

In Science, do children who study for more hours get higher marks?

**Data:** `sdata.get_example("marks")`

**Hint:** Keep the Science rows, then find the correlation between two columns.

### 4.7 Middle

For each shop, give the average, the median and the standard deviation of the sales, and the number of empty cells.

**Data:** `sdata.get_example("shop")`

**Hint:** One word gives several summaries at once; say which ones you want.

### 4.8 Middle

What percent of the pupils passed in each school? Show the three schools with the most.

**Data:** `sdata.get_example("school")`

**Hint:** Find the percent of rows where "passed" is "yes" for each school, then sort the new table.

### 4.9 Challenge

How did the sales of each shop change from month to month? Make a table of the total sales in each month for each shop, and draw it as a line chart with one line per shop.

**Data:** `sdata.get_example("shop")`

**Hint:** Find the total for each shop and each date at once, with every month; then draw lines coloured by shop.

### 4.10 Challenge

Do pupils who eat breakfast get better marks? Find the average mark with and without breakfast, then the same in each school, and draw the school averages as bars coloured by breakfast.

**Data:** `sdata.get_example("school")`

**Hint:** An average for each group; for two groups at once, give both column names in a list.

## Chapter 5. Different chart types

With Lesson 4 of the manual. Answers: [answers/chapter_05_different_chart_types.ipynb](answers/chapter_05_different_chart_types.ipynb)

### 5.1 Starter

How are the marks of the pupils spread out? Draw a histogram of the marks.

**Data:** `sdata.get_example("school")`

### 5.2 Starter

Compare the marks in the three classes with box plots: one box for each class.

**Data:** `sdata.get_example("school")`

### 5.3 Starter

How many pupils were absent for 0 days, for 1 day, for 2 days, and so on? Draw a bar for each number of days absent, as high as its number of rows.

**Data:** `sdata.get_example("school")`

### 5.4 Starter

Draw the marks in each subject as dots, with every pupil's mark to be seen and no dot hiding another.

**Data:** `sdata.get_example("marks")`

### 5.5 Middle

Which fruit makes up the biggest share of all the fruit sold? Find the total for each fruit, and draw the totals as a pie chart with a title.

**Data:** `sdata.get_example("fruit")`

**Hint:** Find a total for each group, start a chart from the new table, then give the pie its labels and its values.

### 5.6 Middle

When is each city warm, and when is it cold? Draw a heatmap with the months along the bottom, one row for each city, and the temperature written in each square.

**Data:** `sdata.get_example("weather")`

**Hint:** A heatmap needs three columns: one for x, one for y, and one for the colour.

### 5.7 Middle

Do pupils who pass sleep longer than pupils who do not? Leave out the rows with an empty sleep cell, draw a violin for each group, and name both axes in plain words.

**Data:** `sdata.get_example("school")`

**Hint:** Clean the table first, then draw the violins, then name the axes.

### 5.8 Middle

How does the rain in Sunnyvale change through the year? Keep only that city, draw its rain as an area, and write under the chart where the numbers come from.

**Data:** `sdata.get_example("weather")`

**Hint:** Keep the rows of one city; an area is a line with the space under it coloured in.

### 5.9 Challenge

In which subject do the marks lie highest? Draw a smooth curve of the marks for each subject, all on one chart, and add a dashed line at the pass mark, 50, with its name on it. Then get the chart to say in words what it shows.

**Data:** `sdata.get_example("marks")`

**Hint:** A density curve is a smooth histogram; colour it by subject. Give the chart a name, so that you can ask it for its words and still show it.

### 5.10 Challenge

Which city is the windiest, and where does its strongest wind come from? Find the average wind speed of each city, then draw the windiest city on a round chart: the wind's direction as the angle, its speed as the distance from the middle. Save the chart as a PNG file.

**Data:** `sdata.get_example("weather")`

**Hint:** Sort the averages to find the city. Then keep its rows and draw a polar chart.

## Chapter 6. Statistics: averages, error bars and fit lines

With Lesson 5 of the manual. Answers: [answers/chapter_06_averages_error_bars_and_fit_lines.ipynb](answers/chapter_06_averages_error_bars_and_fit_lines.ipynb)

### 6.1 Starter

What is the median mark in each subject? Draw a bar for each subject, as high as its median.

**Data:** `sdata.get_example("marks")`

### 6.2 Starter

Is there an interaction between class and breakfast: does the difference breakfast makes change from class to class? Draw the interaction lines for the marks.

**Data:** `sdata.get_example("school")`

### 6.3 Starter

Do the hours of sleep follow a normal (bell) curve? Draw the dots that lie on a straight line when they do.

**Data:** `sdata.get_example("school")`

### 6.4 Starter

What share of the days had 80 customers or fewer? Draw, for each shop, the line that climbs from 0 to 1.

**Data:** `sdata.get_example("shop")`

### 6.5 Middle

How sure are we of the average mark in each subject? Draw the averages as bars, with the 95 % confidence interval as error bars, and write each average on its bar.

**Data:** `sdata.get_example("marks")`

**Hint:** The bars can draw their own error bars; one more word writes the numbers.

### 6.6 Middle

Do more hours of study go with higher marks in the school? Draw a dot for each pupil, add the straight line that fits best with its confidence band, and write its equation on the chart.

**Data:** `sdata.get_example("school")`

**Hint:** First the dots, then the line; the band and the equation are options of the line.

### 6.7 Middle

The temperature in Frostby goes up and comes down again, so a straight line can't follow it. Fit a curve with one bend, and shade the months from June to August.

**Data:** `sdata.get_example("weather")`

**Hint:** Use the number of the month for x, so that a curve can be fitted.

### 6.8 Middle

How do hours and marks go together, and how is each of them spread out? Draw the dots, let a smooth line follow them, and put a small histogram along the top and the right.

**Data:** `sdata.get_example("school")`

**Hint:** A smooth line follows the dots freely; the small histograms are added last.

### 6.9 Challenge

How does the average temperature of the three cities change through the year, and how far apart are the cities? Draw the average of each month as a line with dots, add the standard deviation as error bars, mark the freezing point, and give the chart a title and a small title that says what the error bars are. Then make a table of where each error bar begins and ends.

**Data:** `sdata.get_example("weather")`

**Hint:** A line shows the average by itself when a month has several rows. A finished chart can give back the numbers it drew as a table, and the chain goes on from there.

### 6.10 Challenge

Do the marks follow a normal curve? Find their average and their standard deviation, draw a histogram of the marks, and draw the normal curve with that average and that standard deviation over it.

**Data:** `sdata.get_example("school")`

**Hint:** Find the two numbers first and give them names. Then make a normal distribution from them, and draw it as a curve over the histogram.
