"""The texts of the chart words: whoever types an example gets the chart the entry shows,
and the reasons and boxes name only options the word really has. The lines of code in the docstrings are run by
tests/test_docstring_code.py."""

import ast
import inspect
import re
import textwrap
import warnings

import matplotlib.pyplot as plt
import pytest

from simplydata import learn
from simplydata._method_basis import BASIS
from simplydata._underneath import UNDERNEATH
from simplydata._underneath.check import _axes_of, check_entry, practice_files, run_ours, run_python
from simplydata._underneath import Entry


def _chart_words():
    """The words of the chart groups, which come before the table words in learn.GROUPS."""
    words = []
    for _, keys in learn.GROUPS:
        if "table" in {learn._kind(k) for k in keys}:
            break
        words += [k for k in keys if k not in learn.OPTIONS]
    return words


WORDS = _chart_words()


# ---------------------------------------------------------------- the example draws the chart that is shown
def _steps(source):
    """What the code does, without imports, saving and showing, and without the name a practice table is kept under."""
    kept, steps = {}, []

    class PutBack(ast.NodeTransformer):
        def visit_Name(self, node):
            return kept.get(node.id, node) if isinstance(node.ctx, ast.Load) else node

    def is_chart(node):
        return isinstance(node, ast.Assign) and node.targets[0].id in ("chart", "charts")

    body = [s for s in ast.parse(textwrap.dedent(source)).body if not isinstance(s, (ast.Import, ast.ImportFrom))]
    changed = {s.value.func.value.id for s in body if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call)
               and isinstance(s.value.func, ast.Attribute) and isinstance(s.value.func.value, ast.Name)}
    for step in body:
        if (isinstance(step, ast.Assign) and isinstance(step.targets[0], ast.Name)
                and step.targets[0].id not in changed | {"chart"} and "get_example(" in ast.unparse(step.value)
                and "chart(" not in ast.unparse(step.value)):
            kept[step.targets[0].id] = step.value
            continue
        steps.append(PutBack().visit(step))
    steps = [s for s in steps if not re.search(r"\.(show|save|savefig)\(", ast.unparse(s))
             and not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Name))]
    if steps and is_chart(steps[-1]):  # chart = sdata.put_side_by_side(...) at the end is the chart itself
        steps[-1] = steps[-1].value
    return [ast.unparse(s) for s in steps]


# draw_area is corrected together with its box in another change (what it says about several rows at one x)
DRAWN = [k for k in WORDS if k in UNDERNEATH and UNDERNEATH[k].compare == "chart" and k != "draw_area"]


@pytest.mark.parametrize("key", DRAWN)
def test_the_help_example_is_the_chart_the_entry_shows(key):
    """The manual draws its picture from the entry's own code; the example beside it must be the same chart."""
    assert _steps(learn.HELP_EXAMPLES[key]) == _steps(UNDERNEATH[key].ours_code()), key


# ---------------------------------------------------------------- only options that exist are named
# options of the parent packages, and of other simplydata words that the sentence names
OF_OTHERS = {
    # simplydata options of the word or words the sentence is about
    "draw_border_round_page": {"see_through"},  # chart.save(see_through=)
    "label_colour_bar": {"value", "z"},  # draw_heatmap(value=), draw_contour(z=)
    "label_legend": {"colour"}, "show_legend": {"colour", "shape"}, "use_colour": {"colour", "saturation"},
    "write_letter": {"with_letters"},  # sdata.put_side_by_side(with_letters=)
    # options of the parent packages
    "sdata.get_example": {"parse_dates"}, "draw_boxes": {"saturation"}, "draw_violins": {"cut", "saturation"},
    "draw_density": {"common_norm"}, "draw_count_bars": {"saturation"}, "fit_formula": {"method"},
    "draw_contour": {"method"}, "draw_dots_3d": {"depthshade"},
    "draw_flow_arrows_3d": {"length", "normalize"}, "draw_flow_bands": {"connect", "prior"},
    "draw_hexagon_bins": {"gridsize", "mincnt"}, "draw_triangles_between_points": {"shading"},
    "hide_legend": {"legend"}, "order_legend": {"hue_order"}, "order_x": {"order"},
    "sdata.draw_all_pairs": {"common_norm"},
    "shade_where": {"zorder"}, "show_when_pointing": {"hovermode"}, "use_colours": {"saturation"},
}


def _options_named(text):
    """name= in a sentence; not inside a call such as contourf(..., hatches=[...]) nor a word of its own (table.x())."""
    while re.search(r"\([^()]*\)", re.sub(r"(?<!\w)\(", " ", text)):  # calls, from the inside out
        shorter = re.sub(r"\w\([^()]*\)", "w", text)
        if shorter == text:
            break
        text = shorter
    text = re.sub(r"table\.\w+[^.;]*", "", text)
    return set(re.findall(r"(?<![\w.])([a-z][a-z_]*)=(?!=)", text))


def _own_texts(key):
    entry, texts = UNDERNEATH.get(key), []
    if entry:
        texts += [*entry.choices, entry.also, entry.note]
    for name, basis in BASIS.items():
        if name == key or name.startswith(key + " "):
            texts.append(basis.alternatives)
    return texts


@pytest.mark.parametrize("key", WORDS)
def test_reasons_and_boxes_name_only_options_the_word_has(key):
    has = set(inspect.signature(learn._function(key)).parameters)
    named = {n for text in _own_texts(key) for n in _options_named(text)}
    assert named <= has | OF_OTHERS.get(key, set()), named - has


def test_no_reason_says_an_option_is_missing_that_exists():
    assert "whiskers_reach" in inspect.signature(learn._function("draw_boxes")).parameters
    for key, basis in BASIS.items():
        if key.split(" ")[0] in WORDS:
            assert "there is no option for" not in basis.alternatives, key


# ---------------------------------------------------------------- shape and frame, which chart_facts does not read
def _both_sides(word):
    entry = UNDERNEATH[word]
    value, _ = run_ours(entry)
    ours = _axes_of(value)
    with practice_files():
        theirs, _, _ = run_python(next(source for _, language, source in entry.blocks() if language == "python"))
    return ours, _axes_of(theirs, library_side=True)


def _shape_and_frame(ax):
    ax.figure.canvas.draw()
    shown = ax.axison and any(s.get_visible() for s in ax.spines.values())
    return ax.get_aspect(), ax.get_box_aspect(), shown


@pytest.mark.parametrize("word, at, wanted", [("use_true_shape", 0, 1.0), ("make_square", 1, 1.0),
                                              ("hide_frame", 2, False)])
def test_the_shape_and_the_frame_are_the_same_on_both_sides(word, at, wanted):
    ours, theirs = _both_sides(word)
    assert _shape_and_frame(ours) == _shape_and_frame(theirs)
    assert _shape_and_frame(ours)[at] == wanted
    plt.close("all")


@pytest.mark.parametrize("word, line, instead", [
    ("write_title_on_top", "ax.set_title(", "ax.set_title("),
    ("write_letter", 'ax.set_title("B"', 'ax.set_title("C"'),
    ("draw_threshold_check", "top.plot(at[keep], mean[keep])", "pass"),
    ("draw_threshold_check", "bottom.errorbar(cut, shape,", "bottom.errorbar(cut, shape + 1,"),
])
def test_the_title_the_letter_and_the_curves_are_compared(word, line, instead):
    """Change what the word itself draws in the library code, and the comparison must notice it."""
    entry = UNDERNEATH[word]
    source = entry.code.get("matplotlib") or next(iter(entry.code.values()))
    assert line in source, f"{word}: the code does not draw it"
    if line == instead:
        changed = re.sub(r'ax\.set_title\("[^"]*"', 'ax.set_title("Another title"', source)
    else:
        changed = source.replace(line, instead)
    assert changed != source
    code = {k: changed if v == source else v for k, v in entry.code.items()}
    outcomes = check_entry(Entry(**{**entry.__dict__, "code": code}))
    if any(o.skipped for o in outcomes):
        pytest.skip(outcomes[0].skipped)
    assert outcomes and not any(o.passed for o in outcomes), f"{word}: the comparison did not notice the change"
    plt.close("all")


def test_public_notes_do_not_name_our_test_helper():
    """chart_facts() is a function of the tests; a reader of the manual does not know it."""
    for key, entry in UNDERNEATH.items():
        assert "chart_facts" not in " ".join([entry.note, entry.also, entry.python_note, *entry.choices]), key


def test_examples_give_the_wind_of_the_weather_table_its_own_unit():
    """The table is in km/h (sdata.data.EXAMPLES); add_third_y called it m/s."""
    from simplydata.data import EXAMPLES

    assert "km/h" in str(EXAMPLES["weather"])
    texts = [learn.HELP_EXAMPLES[k] + (inspect.getdoc(learn._function(k)) or "") for k in WORDS]
    texts += [e.ours_code() + "".join(source for _, _, source in e.blocks()) for e in UNDERNEATH.values()]
    assert not [t for t in texts if "Wind (" in t and "Wind (km/h)" not in t]


@pytest.mark.parametrize("word, axis", [("use_scale_x", "x"), ("use_scale_y", "y")])
def test_the_square_root_scale_is_the_same_on_both_sides(word, axis):
    """matplotlib calls every scale made of functions "function", so the places of the numbers are compared too."""
    ours, theirs = (getattr(ax, f"{axis}axis").get_transform() for ax in _both_sides(word))
    numbers = [0.0, 1.0, 4.0, 50.0]
    assert list(ours.transform(numbers)) == list(theirs.transform(numbers)) == pytest.approx([0, 1, 2, 50 ** 0.5])
    plt.close("all")
