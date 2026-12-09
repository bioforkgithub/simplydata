"""Sentences that count rows or columns say the right count (found while writing the book, 2026-12-09)."""
from __future__ import annotations

import simplydata as sdata


def _marks():
    return sdata.table(sdata.get_example("marks"))


def test_remove_smallest_rows_for_each_group_says_how_many_per_group_and_in_all(capsys):
    table = _marks()
    capsys.readouterr()
    table.remove_smallest_rows(1, by="marks", for_each_group_in="subject")
    said = capsys.readouterr().out
    # 1 row in each of the 3 subjects: the sentence must not say "the 3 rows ... for each subject"
    assert "Removed the 1 row with the smallest marks for each subject: 3 rows removed, 51 of 54 rows left." in said


def test_remove_biggest_rows_without_groups_keeps_its_plain_sentence(capsys):
    table = _marks()
    capsys.readouterr()
    table.remove_biggest_rows(2, by="marks")
    said = capsys.readouterr().out
    assert "Removed the 2 rows with the biggest marks: 52 of 54 rows left." in said


def test_undo_of_add_columns_from_says_column_for_one_column(capsys):
    names = sdata.table({"name": ["Asha", "Ben"]})
    names.add_columns_from(sdata.table({"marks": [71, 64]}))
    capsys.readouterr()
    names.undo()
    said = capsys.readouterr().out
    assert "add 1 column from another table" in said
    assert "add 1 columns" not in said
