"""sdata.solve(): what it finds and what it says about it, on equations whose solutions are known beforehand."""

import pytest

import simplydata as sdata
from simplydata import SimplydataError


def test_the_words_claim_no_more_than_the_search(capsys):
    sdata.solve("(x-1)*(x-1.0001)*(x-5) = 0", between=[0, 10])
    out = capsys.readouterr().out
    assert "closer together than one step can be missed" in out and "all solutions" not in out
    assert "2 solutions of (x-1)*(x-1.0001)*(x-5) = 0 were found between 0 and 10" in out
    with pytest.raises(SimplydataError, match="No crossing .* found on 1000 steps") as stopped:
        sdata.solve("(x-1)*(x-1.0001) = 0", between=[0.0005, 3])
    assert "never" not in str(stopped.value)
