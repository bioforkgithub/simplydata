"""Chapter 6 of "Statistics with simplydata": counts and tables, risks and rates.

One Entry per method (docs/stats_book/plan.py says what an entry holds). The code of each entry is taken by key from
an example that a test already runs; the text is written for this book (CC BY 4.0, docs/stats_book/LICENSE).
"""

from __future__ import annotations

from stats_book.plan import Entry

def _e(keys, code):
    return Entry(keys=keys, checklist=(), title="x: y", question="x?", idea="", use_when=(), not_when=(), code=code,
                 reading="", references=())

ENTRIES = [
    _e(("table.compare_counts_of",), ("underneath:table.compare_counts_of",)),
    _e(("sdata.compare_counts",), ("help:sdata.compare_counts",)),
    _e(('table.compare_counts_of test_method="fisher"',), ('underneath:table.compare_counts_of test_method="fisher"',)),
    _e(('table.compare_counts_of test_method="barnard"', 'table.compare_counts_of test_method="boschloo"'),
       ('underneath:table.compare_counts_of test_method="barnard"', 'underneath:table.compare_counts_of test_method="boschloo"')),
    _e(('table.compare_counts_of test_method="g"', 'table.compare_counts_of p_value_by="shuffling"'),
       ('underneath:table.compare_counts_of test_method="g"', 'underneath:table.compare_counts_of p_value_by="shuffling"')),
    _e(('table.compare_counts_of show="cells"',), ('underneath:table.compare_counts_of show="cells"',)),
    _e(('table.compare_counts_of test_method="trend"',), ('underneath:table.compare_counts_of test_method="trend"',)),
    _e(('table.compare_each_pair_of based_on="percents"', 'table.compare_each_pair_of based_on="percents" against='),
       ('underneath:table.compare_each_pair_of based_on="percents"', 'underneath:table.compare_each_pair_of based_on="percents" against=')),
    _e(("table.compare_risks",), ("help:table.compare_risks",)),
    _e(("sdata.compare_risks",), ("help:sdata.compare_risks",)),
    _e(("table.compare_risks allowing_for=",), ("underneath:table.compare_risks allowing_for=",)),
    _e(('table.compare_risks show="attributable fractions"',), ('underneath:table.compare_risks show="attributable fractions"',)),
    _e(("table.find_rate_of", "table.compare_rates"), ("help:table.find_rate_of", "help:table.compare_rates")),
    _e(("sdata.compare_rates", 'table.compare_rates test_method="e-test"'),
       ("help:sdata.compare_rates", 'underneath:table.compare_rates test_method="e-test"')),
    _e(("table.find_rate_of standard_population=", "table.compare_rates standard_rates="),
       ("underneath:table.find_rate_of standard_population=", "underneath:table.compare_rates standard_rates=")),
    _e(("table.count_each interval=",), ("underneath:table.count_each interval=",)),
]
