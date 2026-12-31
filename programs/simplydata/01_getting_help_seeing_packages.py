"""Understanding 103 Packages, chapter 0: Before you start: simplydata's own words
Program 1 of 2: Getting help and seeing the packages

What simplydata is for: These words belong to simplydata itself. They do not hand work to another package.
They help you find words, read lessons, follow the 30-day guide and see which packages did the work.

What this program does: It shows how to find your way in simplydata: every word, help on one word, the
lessons, the packages that did the work, how much memory a word may use, and how to keep the words quiet for a
while.

Read it from the first line to the last. Each step says in plain words what it does and which simplydata job
it is. You do not need to know simplydata to read it. Run it with: python
programs/simplydata/01_getting_help_seeing_packages.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table marks: the made-up marks of 18 students in three subjects.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("marks")
table.show_first_rows(3)

# ---- Step 2: See every word
# This prints every simplydata word with a short example, group by group. The list is long, so the book shows
# only its start.
# simplydata's own job: listing every word with an example.
sdata.show_all_words()

# ---- Step 3: Ask about one word
# sdata.help() explains one word: what it does, its options, and an example you can run. Here it explains
# sort_by.
# simplydata's own job: explaining one word, its options and an example.
sdata.help("sort_by")

# ---- Step 4: Open a lesson
# A lesson is a short example to run, with what each line does and a task at the end. sdata.show_lesson() on
# its own lists the lessons; with a number it opens one.
# simplydata's own job: showing a lesson with an example and a task.
sdata.show_lesson(1)

# ---- Step 5: See which packages did the work
# sdata.show_packages_used() lists the packages that did the work, with their versions and how to cite them,
# and a short list comes at the end of every script. Its versions differ from computer to computer, so the
# book does not print it: here at_end=False only switches the short list off for this program.
# simplydata's own job: listing the packages used and how to cite them.
sdata.show_packages_used(at_end=False)

# ---- Step 6: Let a word use more memory
# A word that needs more than 2 GB of memory stops before it starts, so a big job never freezes your computer.
# This lets each word use up to 4 GB, and then puts back the usual 2 GB.
# simplydata's own job: setting how much memory one word may use.
sdata.use_memory_up_to(gigabytes=4)
sdata.use_memory_up_to()

# ---- Step 7: Hide the answer lines for a while
# Inside a with block, the words do their work but do not print their sentences. Here two words change the
# table quietly, and count_rows() after the block speaks again.
# simplydata's own job: keeping the words quiet inside a block.
with sdata.hide_answer_lines():
    table.keep_rows_where("marks", is_above=50)
    table.sort_by("marks", biggest_first=True)
table.count_rows()


# ---- What you learned
# You can list every word, get help on one word, open a lesson, see and cite the packages that did the work,
# let a word use more memory, and hide the answer sentences inside a block.
