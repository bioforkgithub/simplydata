"""Understanding 103 Packages, chapter 1: simplydata and pandas
Program 8 of 16: Tidying text

What pandas is for: pandas works with tables. A table has rows and columns, like a sheet in Excel. With pandas
you can read a table from a file, look at it, choose rows and columns, clean it, sum it up, join it with
another table and save it again.

What this program does: It tidies text: extra spaces, small and capital letters, text backwards, and letters
with accents.

Read it from the first line to the last. Each step says in plain words what it does and which pandas job it
is. You do not need to know pandas to read it. Run it with: python programs/pandas/08_tidying_text.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table fruit: how many of each fruit two made-up shops sold on five days, and the
# price.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("fruit")
table.show_first_rows(3)

# ---- Step 2: Remove extra spaces
# Extra spaces make "pear" and "pear " two different values. This removes spaces at the start and the end of
# each text, and double spaces inside it. This table is tidy already, so nothing changes.
# pandas job: trimming spaces from text.
table.remove_extra_spaces_in("fruit")
table.get_different_values_in("fruit")

# ---- Step 3: Write text in small letters
# This writes every shop name in small letters.
# pandas job: making text lowercase.
table.turn_into_lowercase("shop")
table.get_different_values_in("shop")

# ---- Step 4: Write text in capital letters
# This writes every fruit in capital letters.
# pandas job: making text uppercase.
table.turn_into_uppercase("fruit")
table.get_different_values_in("fruit")

# ---- Step 5: Start each word with a capital
# This starts each word of the shop names with a capital letter: "corner shop" becomes "Corner Shop".
# pandas job: making text title case.
table.turn_into_title_case("shop")
table.get_different_values_in("shop")

# ---- Step 6: Start each text with a capital
# This writes the first letter of each text as a capital and the rest in small letters, like a sentence.
# pandas job: making text sentence case.
table.turn_into_sentence_case("fruit")
table.get_different_values_in("fruit")

# ---- Step 7: Swap capital and small letters
# This makes every capital letter small and every small letter a capital.
# pandas job: swapping the case of text.
table.turn_into_swapped_case("shop")
table.get_different_values_in("shop")
table.undo()

# ---- Step 8: Write text backwards
# This writes each fruit backwards, from the last letter to the first.
# Polars job: reversing text.
table.turn_into_backwards_text("fruit")
table.get_different_values_in("fruit")
table.undo()

# ---- Step 9: Write accented letters one way
# A letter with an accent, such as "é", can be stored in two ways that look the same but do not match. This
# writes every such letter in one standard way, so the same word always matches.
# pandas job: making the characters of text standard (Unicode normal form).
table.turn_into_standard_characters("shop")


# ---- What you learned
# You can remove extra spaces, write text in small letters, capitals, title case or sentence case, swap the
# case, write text backwards, and write accented letters in one standard way.
