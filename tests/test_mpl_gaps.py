"""matplotlib gaps (design 2026-12-05, proposals.md; decisions J1-J16 under the owner's standing approval).

Each test checks the drawn matplotlib objects (data, not pixels), read from chart.as_matplotlib() or the drawn panel.
Every test of a fix, a new word, option or value fails on the code before this work (main ef5cf14): the job gave a
wrong answer, stopped with an error, or the word did not exist. Results come from matplotlib itself.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError


@pytest.fixture
def weather():
    return sdata.get_example("weather")


def polar_ax(chart):
    return chart.as_matplotlib().axes[0]


# ====================================================================== step 0: fixes
# B1. put_ticks_x on a round chart took the angles as radians: put_ticks_x(0, 90, 180, 270) put ticks at 5156.6,
# 10313.2 ... degrees (ef5cf14).
def test_b1_polar_ticks_x_are_in_degrees(weather):
    chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed")
    ax = polar_ax(chart.put_ticks_x(0, 90, 180, 270, labels=["N", "E", "S", "W"]))
    assert np.allclose(np.rad2deg(ax.get_xticks()), [0, 90, 180, 270])
    assert [t.get_text() for t in ax.get_xticklabels()] == ["N", "E", "S", "W"]


def test_b1_polar_ticks_x_in_the_charts_own_turn():
    hours = pd.DataFrame({"hour": [0.0, 3, 6, 9, 12, 15, 18, 21], "count": [1.0, 2, 4, 8, 9, 7, 5, 2]})
    chart = sdata.chart(hours).draw_polar(angle="hour", distance="count", full_turn=24).put_ticks_x(0, 6, 12, 18)
    ax = polar_ax(chart)
    assert np.allclose(np.rad2deg(ax.get_xticks()), [0, 90, 180, 270])
    assert [t.get_text() for t in ax.get_xticklabels()] == ["0", "6", "12", "18"]  # the hours given, not degrees


# B2. set_range_x(0, 180) on a round chart set the angle limits to 0 to 180 radians: thetamax 10313 degrees.
def test_b2_polar_range_x_is_in_degrees(weather):
    ax = polar_ax(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_x(0, 180))
    assert ax.get_thetamin() == pytest.approx(0)
    assert ax.get_thetamax() == pytest.approx(180)


def test_b2_polar_range_y_still_sets_the_distance(weather):
    ax = polar_ax(sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_y(0, 10))
    assert (ax.get_rmin(), ax.get_rmax()) == pytest.approx((0, 10))


# B3 (J7). get_scales_drawn() on a round chart gave the angle scale in radians (0 to 6.283), kind "numbers".
def test_b3_scales_drawn_reads_angles_in_the_charts_turn(weather):
    chart = sdata.chart(weather).draw_polar(angle="wind_direction", distance="wind_speed").set_range_x(0, 180)
    x = chart.get_scales_drawn().as_pandas().set_index("scale").loc["x"]
    ax = polar_ax(chart)
    assert x["kind"] == "angle"
    assert (x["low"], x["high"]) == pytest.approx((ax.get_thetamin(), ax.get_thetamax()))
    assert (x["low"], x["high"]) == pytest.approx((0, 180))


def test_b3_scales_drawn_angles_in_hours():
    hours = pd.DataFrame({"hour": [0.0, 6, 12, 18], "count": [1.0, 2, 4, 8]})
    chart = sdata.chart(hours).draw_polar(angle="hour", distance="count", full_turn=24)
    x = chart.get_scales_drawn().as_pandas().set_index("scale").loc["x"]
    assert (x["low"], x["high"]) == pytest.approx((0, 24))
    assert x["kind"] == "angle"
