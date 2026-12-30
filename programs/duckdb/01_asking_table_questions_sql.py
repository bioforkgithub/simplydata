"""Understanding 103 Packages, chapter 3: simplydata and DuckDB
Program 1 of 1: Asking a table questions in SQL

What DuckDB is for: DuckDB answers questions about tables written in SQL, the language of databases.
simplydata lets it read a table you have or files on this computer.

What this program does: It asks questions in SQL, the language of databases: first of a table, then of a file.

Read it from the first line to the last. Each step says in plain words what it does and which DuckDB job it
is. You do not need to know DuckDB to read it. Run it with: python
programs/duckdb/01_asking_table_questions_sql.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table river: the water level and the nitrate of a river, measured every day for two
# years at two made-up stations.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("river")
table.show_first_rows(3)

# ---- Step 2: Ask the table a question in SQL
# Inside the query the table is called data. This asks for the average nitrate at each station, and gives the
# answer as a new table. The table itself does not change.
# DuckDB job: running an SQL query on a table.
table.run_sql("SELECT station, avg(nitrate) AS nitrate FROM data GROUP BY station ORDER BY station").show()

# ---- Step 3: Ask a file a question in SQL
# SQL can also read a file without reading it into a table first. This saves the table as a CSV file, and then
# asks the file for the highest water level at each station. The file name goes in single quotes.
# DuckDB job: running an SQL query on a file.
table.save("river.csv")
sdata.run_sql("SELECT station, max(level) AS highest FROM 'river.csv' GROUP BY station ORDER BY station").show()


# ---- What you learned
# You can ask a table a question in SQL, where the table is called data, and ask a file a question without
# reading it first. A query may only read: it never writes a file or opens a web address.
