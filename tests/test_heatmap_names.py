"""Every square of a heatmap stands beside its own names (found while writing the exercise book, 2026-12-24).

Small heatmaps (draw_one_chart_for_each_group_in) share one set of names, but each put its rows and columns in the
order of its own part of the table, so a chart could show a number beside another row's name, with no warning. Here
the number written in every square is looked up in the table by the names the reader sees.
"""

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import pytest

import simplydata as sdata
from simplydata import SimplydataError

matplotlib.use("Agg")

SHOPS = {"shop": ["one", "one", "two", "two"], "day": ["Mon"] * 4, "fruit": ["apple", "pear", "pear", "apple"],
         "count": [1, 2, 3, 4]}
UNEVEN = {"shop": ["one", "one", "one", "two", "two"], "day": ["a", "b", "a", "b", "c"],
          "fruit": ["apple", "pear", "fig", "pear", "apple"], "count": [1, 2, 3, 4, 5]}


@pytest.fixture(autouse=True)
def close_charts():
    yield
    plt.close("all")


def _names(axis):
    return {round(at, 6): label.get_text() for at, label in zip(axis.get_ticklocs(), axis.get_ticklabels())}


def _read(panels):
    seen = {}
    xs = next(n for n in (_names(ax.xaxis) for ax in panels) if any(n.values()))
    ys = next(n for n in (_names(ax.yaxis) for ax in panels) if any(n.values()))
    for ax in panels:
        seen[ax.get_title()] = {(xs[round(t.get_position()[0], 6)], ys[round(t.get_position()[1], 6)]):
                                float(t.get_text()) for t in ax.texts if t.get_text()}
    return seen


def _drawn(chart):
    return _read([ax for ax in _axes(chart) if ax.texts and ax.get_visible()])


def _axes(chart):
    made = chart.as_matplotlib()
    figure = made[0] if isinstance(made, tuple) else getattr(made, "figure", made)
    figure.canvas.draw()
    return figure.axes


def _true(columns, x, y, by="shop"):
    rows = pd.DataFrame(columns)
    return {f"{by} = {g}": {(str(r[x]), str(r[y])): float(r["count"]) for _, r in part.iterrows()}
            for g, part in rows.groupby(by)}


@pytest.mark.parametrize("columns", [SHOPS, UNEVEN], ids=["same names in another order", "some names missing"])
@pytest.mark.parametrize("x, y", [("day", "fruit"), ("fruit", "day")])
def test_every_number_stands_beside_its_own_names(columns, x, y):
    chart = (sdata.table(columns).start_chart().draw_heatmap(x=x, y=y, value="count", with_numbers=True)
             .draw_one_chart_for_each_group_in("shop"))
    assert _drawn(chart) == _true(columns, x, y)


def test_the_practice_table_of_fruit_too():
    fruit = sdata.get_example("fruit")
    rows = fruit.to_pandas() if hasattr(fruit, "to_pandas") else pd.DataFrame(fruit.as_pandas())
    chart = (fruit.start_chart().draw_heatmap(x="day", y="fruit", value="count", with_numbers=True)
             .draw_one_chart_for_each_group_in("shop"))
    seen = _drawn(chart)
    means = rows.groupby(["shop", "day", "fruit"])["count"].mean()
    assert sum(len(v) for v in seen.values()) == len(means)
    for (shop, day, name), value in means.items():
        assert seen[f"shop = {shop}"][(day, name)] == pytest.approx(value, abs=0.06)


def test_squares_by_size_too():
    chart = (sdata.table(SHOPS).start_chart().draw_heatmap(x="day", y="fruit", value="count",
                                                          drawn_as="squares by size")
             .draw_one_chart_for_each_group_in("shop"))
    panels = [ax for ax in _axes(chart) if ax.get_title().startswith("shop")]
    ys = next(n for n in (_names(ax.yaxis) for ax in panels) if any(n.values()))
    for ax, sizes in zip(panels, ({"apple": 1, "pear": 2}, {"pear": 3, "apple": 4})):
        boxes = [path.get_extents() for path in ax.collections[0].get_paths()]
        height = {ys[round((b.y0 + b.y1) / 2, 6)]: b.height for b in boxes}
        assert (height["pear"] > height["apple"]) == (sizes["pear"] > sizes["apple"])


def test_rings_too():
    columns = {"shop": ["one"] * 2 + ["two"] * 2, "part": ["p"] * 4, "ring": ["in", "out", "out", "in"],
               "count": [1, 2, 3, 4]}
    chart = (sdata.table(columns).start_chart().draw_heatmap(x="part", y="ring", value="count", in_rings=True)
             .draw_one_chart_for_each_group_in("shop"))
    panels = [ax for ax in _axes(chart) if ax.get_title().startswith("shop")]
    biggest = [max(ax.patches, key=lambda bar: sum(1 - c for c in bar.get_facecolor()[:3])).get_y() for ax in panels]
    smallest = [min(ax.patches, key=lambda bar: sum(1 - c for c in bar.get_facecolor()[:3])).get_y() for ax in panels]
    names = [t.get_text() for t in panels[0].get_yticklabels()]
    assert names == ["in", "out"]
    assert {biggest[0], smallest[0]} == {0, 1} and biggest[0] != biggest[1]


def test_charts_with_names_of_their_own_keep_only_their_own():
    chart = (sdata.table(UNEVEN).start_chart().draw_heatmap(x="day", y="fruit", value="count", with_numbers=True)
             .draw_one_chart_for_each_group_in("shop", same_x=False, same_y=False))
    panels = [ax for ax in _axes(chart) if ax.get_title().startswith("shop")]
    assert [t.get_text() for t in panels[0].get_yticklabels()] == ["apple", "pear", "fig"]
    assert [t.get_text() for t in panels[1].get_yticklabels()] == ["pear", "apple"]


def test_cluster_in_small_charts_says_what_to_do():
    columns = {"shop": ["one"] * 4 + ["two"] * 4, "day": ["a", "a", "b", "b"] * 2, "fruit": ["x", "y"] * 4,
               "count": [1, 9, 2, 8, 9, 1, 8, 2]}
    chart = sdata.table(columns).start_chart().draw_heatmap(x="day", y="fruit", value="count", cluster=True)
    with pytest.raises(SimplydataError, match="same_x=False, same_y=False"):
        _axes(chart.make_copy().draw_one_chart_for_each_group_in("shop"))
    _axes(chart.make_copy().draw_one_chart_for_each_group_in("shop", same_x=False, same_y=False))


def test_a_heatmap_of_all_columns_does_not_borrow_row_names():
    columns = {"name": ["Ann", "Bo", "Cy", "Di"], "shop": ["one", "one", "two", "two"], "a": [1, 2, 3, 4],
               "b": [5, 6, 7, 8]}
    chart = sdata.table(columns).start_chart().draw_heatmap()
    with pytest.raises(SimplydataError, match="same_y=False"):
        _axes(chart.make_copy().draw_one_chart_for_each_group_in("shop"))
    panels = [ax for ax in _axes(chart.make_copy().draw_one_chart_for_each_group_in("shop", same_y=False))
              if ax.get_title().startswith("shop")]
    assert [[t.get_text() for t in ax.get_yticklabels()] for ax in panels] == [["Ann", "Bo"], ["Cy", "Di"]]


@pytest.mark.parametrize("days", [["Mon", "Tue"], ["a", "b"]])
def test_order_y_holds_when_squares_are_empty(days):
    chart = (sdata.table({"day": days, "fruit": ["pear", "apple"], "count": [1, 2]}).start_chart()
             .draw_heatmap(x="day", y="fruit", value="count", with_numbers=True).order_y("apple", "pear"))
    axes = _axes(chart)
    assert [t.get_text() for t in axes[0].get_yticklabels()] == ["apple", "pear"]
    assert _drawn(chart) == {"": {(days[0], "pear"): 1.0, (days[1], "apple"): 2.0}}
