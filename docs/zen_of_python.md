# simplydata follows the Zen of Python

If you know Python, you know simplydata. Its tables and numbers behave like Python's own objects: `len()` counts
them, a `for` loop goes through numbers, an average is a plain Python number, and `help()` and `dir()` explain
every word. What simplydata adds is words in plain English for the jobs of data work. It does not copy the
syntax of pandas or of any other package; its words were chosen through learning research, and they follow the
same rules that Python itself follows. Those rules are written down in the Zen of Python.

Every example on this page runs. The test `tests/test_zen_page.py` runs each one, so the page always matches the
code.

## The Zen of Python

Python prints these lines when you type `import this`:

```text
The Zen of Python, by Tim Peters

Beautiful is better than ugly.
Explicit is better than implicit.
Simple is better than complex.
Complex is better than complicated.
Flat is better than nested.
Sparse is better than dense.
Readability counts.
Special cases aren't special enough to break the rules.
Although practicality beats purity.
Errors should never pass silently.
Unless explicitly silenced.
In the face of ambiguity, refuse the temptation to guess.
There should be one-- and preferably only one --obvious way to do it.
Although that way may not be obvious at first unless you're Dutch.
Now is better than never.
Although never is often better than *right* now.
If the implementation is hard to explain, it's a bad idea.
If the implementation is easy to explain, it may be a good idea.
Namespaces are one honking great idea -- let's do more of those!
```

The Zen of Python, by Tim Peters (PEP 20, public domain): https://peps.python.org/pep-0020/

## How simplydata follows it

### Explicit is better than implicit

Each step says what it did. When a word changes a table, it prints how many rows it kept or changed, and how
to take the step back. Nothing happens to your data without a line that tells you.

```python
import simplydata as sdata

table = sdata.get_example("marks")
table.keep_rows_where("subject", is_equal_to="Maths")
# prints: Kept 18 of 54 rows where subject is "Maths". The table was changed (table.undo() takes it back).
```

### Readability counts

A word is a short sentence: a verb, then what it acts on. Options are written with their names, so a line can
be read aloud. A longer piece of work is a chain, one step per line inside parentheses, and reads from top to
bottom like a recipe.

```python
import simplydata as sdata

(
    sdata.get_example("marks")
    .keep_rows_where("subject", is_equal_to="Maths")
    .sort_by("marks", biggest_first=True)
    .show_first_rows()
)
```

### Errors should never pass silently

When a word cannot do what you asked, it stops at that word and says why, with the words that would work.
A misspelt column is not turned into an empty result.

```python
import simplydata as sdata

table = sdata.get_example("marks")
try:
    table.find_average_of("mark")
except sdata.SimplydataError as problem:
    print(problem)
# Column "mark" not found.
# Did you mean "marks"?
```

The same holds for results. A test that finds no clear difference does not quietly suggest that the groups are
the same: the result sentence says that a large p-value does not show that.

```python
import simplydata as sdata

table = sdata.get_example("marks")
table.keep_rows_where("subject", is_equal_to="Maths")
table.compare_averages_of("marks", for_each_group_in="class")
# ... (p = 0.244). This does not show that the groups are alike.
```

### In the face of ambiguity, refuse the temptation to guess

When a line can be read in two ways, simplydata does not pick one for you. It stops and shows both readings,
so you choose. In the first example below, `"hours"` could be a second column to average or the column of
groups. In the second, the two tables could be matched on more than one column.

```python
import simplydata as sdata

table = sdata.get_example("marks")
try:
    table.find_average_of("marks", "hours")
except sdata.SimplydataError as problem:
    print(problem)
# ... can be read two ways, and "hours" is a number column, so simplydata does not choose:
#   the average of each column:  table.find_average_of(["marks", "hours"])
#   the average of "marks" for each value of "hours":  table.find_average_of("marks", for_each_group_in="hours")

ages = sdata.table({"name": ["Asha", "Ben"], "age": [9, 10]})
try:
    table.join_with(ages)
except sdata.SimplydataError as problem:
    print(problem)
# join_with() needs using= to say which column to match rows on, for example table.join_with(other, using="name").
```

### There should be one obvious way to do it

Each job has one word, and words for similar jobs are built alike. Once you know `find_average_of`, you can
guess `find_median_of`, `find_total_of` and `find_biggest_of`. The words for numbers are the same, without
`_of`, because numbers need no column name. A name from another tool, such as `.mean()`, does not open a second
way: it stops and points to the simplydata word.

```python
import simplydata as sdata

table = sdata.get_example("marks")
table.find_average_of("marks")
table.find_median_of("marks")
table.find_biggest_of("marks")

marks = table.get_column("marks")
marks.find_average()

try:
    table.mean()
except sdata.SimplydataError as problem:
    print(problem)
# simplydata has no step called .mean().
# In simplydata this is table.find_average_of("marks").
```

### Simple is better than complex

A common job is one word. To compare the averages of groups, you do not choose a test, check its conditions and
then format the answer yourself: one word chooses the usual test, says which one it used and why, and notes
anything in the data that needs care.

```python
import simplydata as sdata

table = sdata.get_example("marks")
table.compare_averages_of("height", for_each_group_in="class")
```

### If the implementation is hard to explain, it's a bad idea

Every result is a sentence that explains itself: what was found, which method found it, and what the result does
and does not show. Every word also explains itself in Python's own way: `help()` shows what it does, with an
example.

```python
import simplydata as sdata

table = sdata.get_example("marks")
help(table.find_average_of)
```

## Python habits that work in simplydata

Each habit below works today, and the test runs each one.

- `len()` counts the numbers in a list of numbers, and `len(table)` counts the rows of a table.
- `for x in numbers:` goes through the numbers one by one.
- `in` asks whether a number is among the numbers.
- `sum()`, `min()`, `max()`, `sorted()` and `list()` work on numbers.
- Numbers can be made from a `range`, a `tuple` or an `array.array`.
- A table can be made from a dict of lists or from a list of dicts.
- `pathlib.Path` works wherever a file name is asked for, to read and to save.
- Python's `datetime.datetime` values go into a table as dates, so the date words work on them.
- A single answer is a plain Python number, so `float()`, `round()` and f-strings work on it.
- `help()` and `dir()` work on tables, on numbers and on each word.
- `"marks" in table` asks whether the table has that column, as `in` on a dict asks about its keys.
- `for row in table` and `list(table)` give each row as a dict (as `table.get_row` gives it). `dict(table)` could
  mean the columns or the rows, so it does not guess: it stops and shows the line for each.
- `table == other` gives one True or False (the answer of `table.check_if_same_as(other)`), and `formula == formula`
  compares their text.
- `except KeyError`, `ValueError`, `TypeError`, `FileNotFoundError` and `IndexError` catch simplydata's stops: a
  missing column is a `KeyError`, a missing file a `FileNotFoundError`, a row that is not there an `IndexError`
  (each is also a `sdata.SimplydataError`).
- `datetime.date` values, `decimal.Decimal` numbers and generators work as input.
- `result.get_cell_at("p-value")` reads the only row of a one-row result, such as a test's, without `row=`.
- `grid.shape` gives the size as NumPy does, such as `(2, 3)`.
- Positions count from 0, as in Python: `numbers[0]` and `numbers.get_number_at(0)` are the first number,
  `numbers[-1]` the last, `table.get_row(0)` the first row and `table.get_cell_at(row=0, column="marks")` its mark.

```python
import array
import datetime
from pathlib import Path

import simplydata as sdata

numbers = sdata.number_list([3, 1, 2])
print(len(numbers))                        # 3
for x in numbers:
    print(x)
print(2 in numbers)                        # True
print(sum(numbers), min(numbers), max(numbers))   # 6 1 3
print(sorted(numbers), list(numbers))      # [1, 2, 3] [3, 1, 2]

sdata.number_list(range(1, 6))
sdata.number_list((1, 2, 3))
sdata.number_list(array.array("d", [1.5, 2.5]))

sdata.table({"name": ["Asha", "Ben"], "marks": [61, 70]})
sdata.table([{"name": "Asha", "marks": 61}, {"name": "Ben", "marks": 70}])
rain = sdata.table({"day": [datetime.datetime(2026, 1, 1), datetime.datetime(2026, 2, 1)], "rain": [4, 0]})
rain.find_total_of("rain", for_each_group_in="day", every="month")

table = sdata.get_example("marks")
print(len(table))                          # 54 rows
table.save(Path("marks.csv"))
again = sdata.table(Path("marks.csv"))

average = table.find_average_of("marks")
print(float(average), round(average, 1))   # 64.9074074074074 64.9
print(f"The average is {average:.1f}")     # The average is 64.9

help(table.find_average_of)
print("find_average_of" in dir(table))     # True

print("marks" in table)                    # True
first = list(table)[0]                     # {'name': 'Asha', 'class': 'A', ...}
columns = {name: list(table.get_column(name)) for name in table.get_column_names()}   # the columns
print(table == sdata.table(Path("marks.csv")))   # True
try:
    table.get_column("markz")
except KeyError as problem:
    print(problem)                         # Column "markz" not found. Did you mean "marks"? ...

result = table.compare_averages_of("marks", for_each_group_in="class")
print(result.get_cell_at("p-value"))
print(sdata.number_grid([[1, 2, 3], [4, 5, 6]]).shape)   # (2, 3)

marks = table.get_column("marks")
print(marks[0], marks[-1], list(marks[1:3]))   # 61 71 [66, 77]: as a Python list
print(marks.get_number_at(0))              # 61, the first number
print(table.get_row(0)["name"])            # Asha, the first row
print(table.get_cell_at(row=0, column="marks"))   # 61
print(table.get_cell_at(row=-1, column="name"))   # Rosa, the last row
```

## Where simplydata chooses differently, on purpose

One choice differs from what a Python programmer might expect. It is deliberate.

**Words change the table itself.** In Python, `list.sort()` changes the list in place, and simplydata's words do
the same with a table. Because of that, every step can be taken back: `table.undo()` undoes the last one. To keep
the original as it was, start with `table.make_copy()` and work on the copy.

```python
import simplydata as sdata

table = sdata.get_example("marks")
table.keep_rows_where("subject", is_equal_to="Maths")
print(len(table))       # 18
table.undo()
print(len(table))       # 54

original = sdata.get_example("marks")
maths = original.make_copy()
maths.keep_rows_where("subject", is_equal_to="Maths")
print(len(maths), len(original))   # 18 54
```

## Positions count from 0, as in Python

Every position in simplydata counts from 0, as Python's lists, `range()`, `enumerate()`, pandas and NumPy do:
0 is the first and -1 the last. Words that give a position back give one you can use straight away in Python,
and printed tables number their rows from 0. Numbers and grids take square brackets as a Python list and a NumPy
array do. A table does not: `table[...]` is pandas syntax, so it stops and names the word to use. A run with `to=`
includes both ends, as people say "rows 10 to 20".

```python
import simplydata as sdata

numbers = sdata.number_list([61, 66, 77, 52])
print(numbers[0], numbers[-1])             # 61 52
print(list(numbers[1:3]))                  # [66, 77]
print(numbers.get_number_at(0))            # 61
where = numbers.find_where_biggest()       # 2
print(list(numbers)[where])                # 77

table = sdata.get_example("marks")
print(table.get_row(0)["name"])            # Asha: the first row
print(table.get_cell_at(row=0, column="marks"))   # 61
table.keep_rows_by_position(0, to=2)       # rows 0, 1 and 2

try:
    table[0]
except sdata.SimplydataError as problem:
    print(problem)
# Row [0] is table.get_row(0): positions count from 0, as in Python (0 is the first, -1 the last).
```
