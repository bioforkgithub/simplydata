"""What the words say about their own answers: a doubt is said in the first sentence, and an ordinary answer gets none.
The numbers are the parent's in every case."""

from __future__ import annotations

import math

import numpy as np
import pytest

import simplydata as sdata


def said_by(capsys, call):
    capsys.readouterr()
    found = call()
    return found, capsys.readouterr().out


def refused(call) -> str:
    with pytest.raises(sdata.SimplydataError) as error:
        call()
    return " ".join(str(error.value).split())


# ---- areas: a narrow peak that was not seen
@pytest.mark.parametrize("formula, low, high, place", [
    ("exp(-10000*(x - 50)**2)", 0, 1000, "50"),
    ("exp(-30*(x - 600/7)**2)", 0, 1000, "85.7"),
    ("2 + exp(-10000*(x - 50)**2)", 0, 1000, "50"),
    ("heaviside(x - 50) - heaviside(x - 50.02)", 0, 1000, "50"),
])
def test_an_area_that_missed_a_narrow_peak_says_so_first(capsys, formula, low, high, place):
    from scipy import integrate

    from simplydata._maths_formula import read_formula

    read = read_formula(formula)
    found, out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))
    assert found == integrate.quad(lambda x: float(read({"x": x})), low, high)[0]  # the number stays the parent's
    first = out.splitlines()[0]
    assert "a narrow part of the curve was missed: at x = " + place in first
    assert "error below" not in out and "narrower between=" in first and "exactly=True" in first


def test_an_area_that_saw_one_value_only_says_what_it_does_not_know(capsys):
    found, out = said_by(capsys, lambda: sdata.find_area_under("exp(-10000000*(x - 100/7)**2)", between=[0, 1000]))
    assert found == 0
    first = out.splitlines()[0]
    assert "if the curve has no narrow peak: the formula gave 0 at every one of the 21 places" in first
    assert "error below" not in out


ORDINARY_AREAS = [
    ("x**2", 0, 3), ("x", -1, 1), ("0*x + 3", 0, 5), ("sin(x)", 0, math.pi), ("sin(x)", 0, 2 * math.pi),
    ("cos(x)**2 + sin(x)**2", 0, 5), ("exp(-x**2)", 0, "infinity"), ("exp(-x**2)", "-infinity", "infinity"),
    ("exp(x)", "-infinity", 0), ("1/x", 1, 10), ("1/x**2", 1, "infinity"), ("log(x)", 0, 1), ("1/sqrt(x)", 0, 1),
    ("sqrt(x)", 0, 4), ("abs(x)", -1, 2), ("exp(-1000*x)", 0, 1), ("x**20", 0, 1), ("exp(10*x)", 0, 1),
    ("1/(1 + x**2)", "-infinity", "infinity"), ("x*exp(-x)", 0, "infinity"), ("tan(x)", 0, 1),
    ("exp(-(x - 5)**2/2)", 0, 10), ("heaviside(x)", 1, 2), ("floor(x)", 0, 1), ("sign(x)", 0, 5),
    ("heaviside(x - 2)", 0, 5), ("x**3 - 3*x", -2, 2), ("1/(x**2 + 0.01)", -1, 1), ("sqrt(1 - x**2)", -1, 1),
    ("x**0.1", 0, 1), ("sinh(x)", -1, 1), ("log(x)**2", 0, 1), ("exp(-x)*cos(5*x)", 0, "infinity"),
    ("abs(x - 0.3)**(-0.2)", 0.3, 1), ("sin(10*x)", 0, 3), ("5000 + x", 0, 1),
    ("exp(-(x - 53)**2)", 0, 1000),
]


@pytest.mark.parametrize("formula, low, high", ORDINARY_AREAS)
def test_an_ordinary_area_gets_no_warning(capsys, formula, low, high):
    out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))[1]
    assert "(error below" in out.splitlines()[0]
    assert "missed" not in out and "not sure" not in out and "Note" not in out


@pytest.mark.parametrize("formula, low, high, by", [
    ("sin(x)", 0, 2 * math.pi, "tanh-sinh"), ("x", -1, 1, "cubature"), ("abs(x)", -1, 2, "tanh-sinh"),
    ("log(x)", 0, 1, "gauss"), ("x**20", 0, 1, "gauss"), ("1/sqrt(x)", 0, 1, "tanh-sinh"),
    ("exp(-x**2)", 0, 5, "quasi monte carlo"), ("x**3 - 3*x", -2, 2, "romberg on even steps"),
])
def test_an_ordinary_area_by_another_method_gets_no_doubt(capsys, formula, low, high, by):
    first = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high],
                                                          test_method=by))[1].splitlines()[0]
    assert "missed" not in first and "not sure" not in first and first.endswith(").")


# ---- areas and volumes: SciPy's own doubt
@pytest.mark.parametrize("formula, low, high, words", [
    ("1/(x - 0.3)**2", 0, 1, "it may be infinite, or not settle on a number at all."),
    ("1/x", -1, 2, "it may be infinite, or not settle on a number at all."),
    ("1/x", 1, "infinity", "it ran out of steps before the error was small (its estimate of the error: 8.2)."),
])
def test_a_doubt_of_scipy_stands_in_the_first_sentence(capsys, formula, low, high, words):
    out = said_by(capsys, lambda: sdata.find_area_under(formula, between=[low, high]))[1]
    assert f"but SciPy is not sure of this number: {words}" in out.splitlines()[0]
    assert "error below" not in out
    assert "Note from SciPy: " in out


def test_equal_notes_of_a_volume_are_said_once_with_their_count(capsys):
    out = said_by(capsys, lambda: sdata.find_volume_under("1/y + x",
                                                          between={"x": [0, 1], "y": [0, 1]}))[1]
    notes = [line for line in out.splitlines() if line.startswith("Note from SciPy")]
    assert len(notes) == 1 and "Note from SciPy (given 21 times): " in out


def test_an_ordinary_volume_keeps_its_sentence(capsys):
    out = said_by(capsys, lambda: sdata.find_volume_under("x * y", between={"x": [0, 1], "y": [0, 2]}))[1]
    assert "y from 0 to 2: 1 (error below" in out and "Note" not in out


# ---- paths over time
PULSE = "dv/dt = -0.05*v + 500*(heaviside(t - 50) - heaviside(t - 50.02))"


def test_a_path_that_stepped_over_a_switch_says_so_and_the_advice_works(capsys):
    from scipy import integrate

    table, out = said_by(capsys, lambda: sdata.find_path_over_time(PULSE, at_start={"v": 0}, between=[0, 100],
                                                                   time_step=50))
    parent = integrate.solve_ivp(lambda t, y: [-0.05 * y[0] + 500 * (np.heaviside(t - 50, .5)
                                                                    - np.heaviside(t - 50.02, .5))],
                                 (0, 100), [0.0], t_eval=[0, 50, 100], rtol=1e-6, atol=1e-6)
    np.testing.assert_array_equal(table.as_pandas()["v"].to_numpy(), parent.y[0])
    assert "Note: the formula switches at t = 50 and at t = 50.02, and the solver crossed the part between them" in out
    assert "between=[0, 50], between=[50, 50.02] and between=[50.02, 100]" in out
    value = 0.0
    for piece in ([0, 50], [50, 50.02], [50.02, 100]):
        table, out = said_by(capsys, lambda: sdata.find_path_over_time(PULSE, at_start={"v": value}, between=piece))
        value = float(table.as_pandas()["v"].iloc[-1])
        assert "switches" not in out
    # by hand: 500/0.05 * (1 - exp(-0.05*0.02)) at the end of the pulse, then it dies away until t = 100
    assert value == pytest.approx(10000 * (1 - math.exp(-0.001)) * math.exp(-0.05 * 49.98), rel=1e-4)


ORDINARY_PATHS = [
    ("dy/dt = -0.5*y", 10), ("dy/dt = 0.3*y*(1 - y/100)", 5), ("dy/dt = 2", 0), ("dy/dt = 2*t", 1),
    ("dy/dt = sin(t)", 0), ("dy/dt = -y + cos(t)", 0), ("dy/dt = heaviside(t - 5)", 0),
    ("dy/dt = -y + heaviside(t - 5)", 1), ("dy/dt = heaviside(t - 2) - heaviside(t - 7)", 0),
    ("dy/dt = -0.5*y + 3*(heaviside(t - 3) - heaviside(t - 6))", 0), ("dy/dt = sign(t - 4)", 0),
    ("dy/dt = -y*heaviside(t - 1)", 3), ("dy/dt = heaviside(t)", 0), ("dy/dt = heaviside(t - 50)", 0),
    ("dy/dt = -0.1*(y - 20)", 90), ("dy/dt = sqrt(y)", 1), ("dy/dt = heaviside(y - 3)", 4),
    ("dy/dt = -y**2", 1), ("dy/dt = exp(-t)", 0), ("dy/dt = 1/(1 + t)", 0), ("dy/dt = 0.1*t*y", 1),
    ("dy/dt = -2*(y - 1)", 0), ("dy/dt = sign(sin(t))", 0), ("dy/dt = 3 - 0.2*y", 0), ("dy/dt = y - t", 1),
    ("dy/dt = floor(t)", 0), ("dy/dt = abs(t - 5)", 0), ("dy/dt = -0.05*y*heaviside(5 - t)", 8),
    ("d2y/dt2 = -4*y", {"y": 1, "dy/dt": 0}), ("d2y/dt2 = -9.81", {"y": 100, "dy/dt": 0}),
    ("d2y/dt2 = -y - 0.2*dy/dt + heaviside(t - 4)", {"y": 0, "dy/dt": 0}),
]


@pytest.mark.parametrize("equation, start", ORDINARY_PATHS)
def test_an_ordinary_path_gets_no_warning(capsys, equation, start):
    start = start if isinstance(start, dict) else {"y": start}
    for more in ({}, {"time_step": 2.5}):
        out = said_by(capsys, lambda: sdata.find_path_over_time(equation, at_start=start, between=[0, 10], **more))[1]
        assert "Note" not in out and "not in the table" not in out


def test_the_solver_that_steps_over_a_long_pulse_says_so(capsys):
    equation = "dy/dt = heaviside(t - 2) - heaviside(t - 7)"  # y ends at 5
    for by, right in (("LSODA", False), ("RK45", True)):
        table, out = said_by(capsys, lambda: sdata.find_path_over_time(equation, at_start={"y": 0}, between=[0, 10],
                                                                       test_method=by))
        assert (abs(table.as_pandas()["y"].iloc[-1] - 5) < 0.001) == right
        assert ("the formula switches at t = 2 and at t = 7" in out) == (not right)


def test_a_partial_derivative_is_not_a_known_value():
    said = refused(lambda: sdata.find_path_over_time("du/dt = 0.5*d2u/dx2", at_start={"u": 1}, between=[0, 1]))
    assert "known=" not in said
    assert "a slope along another letter than t (d2u/dx2)" in said and "this word does not solve it" in said
    said = refused(lambda: sdata.find_path_over_time("du/dt = -c*du/dx", at_start={"u": 1}, between=[0, 1]))
    assert "(du/dx)" in said and "known=" not in said
    said = refused(lambda: sdata.find_path_over_time("dy/dt = r*y", at_start={"y": 1}, between=[0, 1]))
    assert "known={'r': 0.3}" in said  # a letter without a value keeps its advice


def test_second_order_equations_in_a_list_are_written_as_two_that_work(capsys):
    pair = ["d2x/dt2 = -7*x + 3*y - 0.1*dx/dt", "d2y/dt2 = 3*x - 4*y"]
    said = refused(lambda: sdata.find_path_over_time(pair, at_start={"x": 1, "y": 0}, between=[0, 1]))
    two = ["dx/dt = vx", "dvx/dt = -7*x + 3*y - 0.1*vx", "dy/dt = vy", "dvy/dt = 3*x - 4*y"]
    assert "[" + ", ".join(f'"{e}"' for e in two) + "]. vx and vy then change too" in said
    table = sdata.find_path_over_time(two, at_start={"x": 1, "vx": 0, "y": 0, "vy": 0}, between=[0, 1])
    assert list(table.as_pandas().columns) == ["time", "x", "vx", "y", "vy"]


def test_a_stop_between_two_times_of_the_table_says_that_it_is_not_in_it(capsys):
    def path(**more):
        return sdata.find_path_over_time("dh/dt = -0.1*sqrt(h)", at_start={"h": 4}, between=[0, 60],
                                         stop_when="h <= 0.5", **more)

    table, out = said_by(capsys, lambda: path(time_step=5))
    last = table.as_pandas()["time"].iloc[-1]
    assert f"That moment is not in the table, whose last row is t = {last:g}; without time_step=" in out
    table, out = said_by(capsys, path)
    assert "not in the table" not in out and table.as_pandas()["h"].iloc[-1] == pytest.approx(0.5, abs=1e-5)


def test_a_value_that_shoots_up_is_not_called_an_empty_tank():
    grows = dict(equations="dy/dt = y**2", at_start={"y": 1}, between=[0, 2])
    said = refused(lambda: sdata.find_path_over_time(**grows))
    assert "stopped early at t = 1:" in said and "y shoots up there" in said
    assert 'stop_when="y >= 1000"' in said and "tank" not in said and "stiff" not in said
    sdata.find_path_over_time(**grows, stop_when="y >= 1000")
    said = refused(lambda: sdata.find_path_over_time(**grows, time_step=0.4))
    assert "stopped early at t = 1:" in said  # the solver's own last time, not the last one of the table
    said = refused(lambda: sdata.find_path_over_time("dy/dt = -y**2", at_start={"y": -1}, between=[0, 2]))
    assert "y falls without end there" in said and 'stop_when="y <= -1000"' in said


def test_the_stiff_solver_is_not_advised_after_itself():
    stops = dict(equations="dh/dt = 1/(1 - t)", at_start={"h": 1}, between=[0, 2])
    assert 'test_method="stiff"' in refused(lambda: sdata.find_path_over_time(**stops))
    said = refused(lambda: sdata.find_path_over_time(**stops, test_method="stiff"))
    assert 'test_method="stiff"' not in said and "h <= 0.001" in said and "or a shorter between=" not in said


def test_an_answer_dsolve_leaves_as_an_equation_does_not_deny_a_formula(needs_sympy):
    said = refused(lambda: sdata.find_path_over_time("dy/dt = 0.8*y*(1 - y/12)", at_start={"y": 0.5}, between=[0, 1],
                                                     exactly=True))
    assert "A formula for y may still exist; simplydata does not work it out." in said


# ---- the biggest and smallest value
def test_a_peak_that_is_not_the_biggest_value_is_not_called_so(capsys):
    wave = " + ".join(f"4/(pi*{k})*sin({k}*x)" for k in range(1, 40, 2))
    table, out = said_by(capsys, lambda: sdata.find_where_biggest(wave, between=[0.01, 0.5]))
    first = out.splitlines()[0]
    row = table.as_pandas().iloc[0]
    assert row["biggest value"] == pytest.approx(1.06682, abs=1e-5)  # Brent's number stays
    assert first.startswith("A peak of ") and "The biggest value" not in out
    assert "but it is not the biggest value: x = 0.0789447 gives a higher one, 1.17916." in first
    first = said_by(capsys, lambda: sdata.find_where_smallest(f"-({wave})", between=[0.01, 0.5]))[1].splitlines()[0]
    assert first.startswith("A dip of ") and "x = 0.0789447 gives a lower one, -1.17916." in first


@pytest.mark.parametrize("formula, low, high", [
    ("x**2 - 4*x + 1", 0, 5), ("sin(x)", 0, 3), ("cos(x)", 0, 6), ("x*exp(-x)", 0, 10), ("x", 0, 1), ("-x**2", -1, 1),
    ("x**3 - 3*x", -1.5, 1.5), ("exp(-x**2)", -3, 3), ("log(x)", 1, 5), ("sqrt(x)", 0, 4), ("1/(1 + x**2)", -2, 2),
    ("x**4 - x**2", 0, 1), ("abs(x)", -1, 2), ("tanh(x)", -2, 2), ("x*(10 - x)", 0, 10), ("sin(x)/x", 0.1, 3),
    ("x**2*exp(-x)", 0, 8), ("5", 0, 1), ("cosh(x)", -1, 1), ("(x - 1/3)**2 + 2", 0, 5), ("sqrt(1 - x**2)", -1, 1),
    ("abs(x - 1/3)**0.5", 0, 1), ("x + 1/x", 0.2, 4), ("exp(x) - 3*x", 0, 2), ("2*x + 5", -3, 3),
    ("sin(x) + x", 0, 5), ("x**2 + 54/x", 1, 9), ("10*x - x**1.5", 0, 50), ("log(x)/x", 1, 10), ("x**0.3 - x", 0, 1),
])
def test_an_ordinary_peak_or_dip_is_still_the_biggest_or_smallest(capsys, formula, low, high):
    if formula == "5":
        formula = "5 + 0*x"
    # both ways round: the first sentence holds the doubt only where a checked point is really better
    for word, sign in (("biggest", 1), ("smallest", -1)):
        table, out = said_by(capsys, lambda: getattr(sdata, f"find_where_{word}")(formula, between=[low, high]))
        value = table.as_pandas()[f"{word} value"].iloc[0]
        from simplydata._maths_formula import read_formula

        ys = np.asarray(read_formula(formula)({"x": np.linspace(low, high, 200)}), dtype=float) * np.ones(200)
        better = np.nanmax(sign * ys) > sign * value + 1e-9 * (1 + abs(value))
        assert out.startswith(f"The {word} value of ") == (not better)


def test_one_step_is_not_one_steps(capsys):
    path = said_by(capsys, lambda: sdata.find_path_between_ends("d2y/dx2 = 2", at_ends={"y": [0, 1]},
                                                                between=[0, 1]))[1]
    assert " 1 steps" not in path and "after 1 step on" in path


# ---- frequencies, grids and sets
def test_a_peak_of_rounding_is_not_named_as_a_cycle(capsys):
    t = np.arange(256) / 256
    out = said_by(capsys, lambda: sdata.number_list(list(np.sin(2 * np.pi * 10 * t))).find_spectrum(
        time_step=1 / 256))[1]
    assert "has frequency 10 per" in out and "next" not in out
    small = np.sin(2 * np.pi * 10 * t) + 1e-9 * np.sin(2 * np.pi * 40 * t)  # small, but far above the rounding
    out = said_by(capsys, lambda: sdata.number_list(list(small)).find_spectrum(time_step=1 / 256))[1]
    assert "; next: 40 per" in out


@pytest.mark.parametrize("show, change", [("power", lambda p: p), ("amplitude", np.sqrt),
                                          ("decibels", lambda p: 10 * np.log10(p))])
def test_the_chart_and_the_sentence_leave_out_the_same_rounding(show, change):
    from simplydata._signals import strongest_cycles

    freq = np.arange(9.0)
    power = np.array([1e-32, 1e-32, 5.0, 1e-32, 1e-30, 1e-32, 2.0, 1e-32, 1e-33])
    assert list(strongest_cycles(freq, change(power), show=show)) == [2, 6]


def test_an_answer_with_unsure_digits_is_not_called_exact(capsys):
    from scipy import linalg

    grid = sdata.number_grid([[1, 1], [1, 1.0000000000001]])
    x, out = said_by(capsys, lambda: grid.solve_for([2, 2.0000000000001]))
    np.testing.assert_array_equal(x.as_numpy(), linalg.solve(grid.as_numpy(), [2, 2.0000000000001]))
    assert "but not all its digits are sure: " in out and " exactly:" not in out
    assert "grid.find_condition_number()" in out and "exactly=True" in out
    out = said_by(capsys, lambda: sdata.number_grid(linalg.hilbert(13)).solve_for([1.0] * 13))[1]
    assert "but not all its digits are sure: " in out and "Note from SciPy" in out and "exactly=True" not in out


def test_an_ordinary_grid_is_solved_exactly_as_before(capsys):
    numbers = np.random.default_rng(1)
    grids = [numbers.normal(size=(n, n)) for n in range(1, 31)]
    grids += [np.diag([1.0, 1e12]), np.array([[1e9, 2e9], [3.0, 1.0]]), np.array([[2.0, 1.0], [1.0, 3.0]])]
    for values in grids:
        out = said_by(capsys, lambda: sdata.number_grid(values).solve_for(list(range(1, len(values) + 1))))[1]
        assert out.startswith("x solves grid times x = b exactly: ") and "Note" not in out


def test_the_diagonal_form_says_when_its_order_is_another_one(capsys):
    out = said_by(capsys, lambda: sdata.number_grid([[80, 30, 0], [30, -20, 0], [0, 0, 40]]).break_down(
        test_method="diagonal form"))[1]
    assert "The eigenvalues in D are in SciPy's order (88.3095, -28.3095, 40); grid.find_eigenvalues() lists them " \
           "biggest first" in out
    out = said_by(capsys, lambda: sdata.number_grid([[3, 0], [0, 1]]).break_down(test_method="diagonal form"))[1]
    assert "The eigenvalues in D" not in out


def test_exact_directions_with_fractions_are_not_called_whole_numbers(capsys, needs_sympy):
    out = said_by(capsys, lambda: sdata.number_grid([[1, 2, 3], [4, 5, 7]]).find_null_space(exactly=True))[1]
    assert "1/3" in out and "whole-number" not in out and "These are SymPy's exact directions" in out
    out = said_by(capsys, lambda: sdata.number_grid([[1, 1]]).find_null_space(exactly=True))[1]
    assert "SymPy's simplest whole-number directions" in out


def test_directions_given_as_rows_get_a_hint(capsys):
    angles, out = said_by(capsys, lambda: sdata.number_grid([[3, 1, -8]]).find_angles_to(
        sdata.number_grid([[0, 0, -1]])))
    assert list(angles.as_numpy()) == [0]
    assert "If your directions are the rows, turn both grids first with grid.swap_rows_and_columns()." in out
    angles, out = said_by(capsys, lambda: sdata.number_grid([[3], [1], [-8]]).find_angles_to(
        sdata.number_grid([[0], [0], [-1]])))
    assert angles.as_numpy()[0] == pytest.approx(21.5681, abs=1e-4) and "Note" not in out


def test_no_real_place_does_not_mean_no_place(capsys, needs_sympy):
    out = said_by(capsys, sdata.formula("1/(z**2 + 2*z + 5)").find_where_undefined)[1]
    assert "none among the real numbers" in out


def test_an_endless_set_is_said_in_words(capsys, needs_sympy):
    out = said_by(capsys, lambda: sdata.solve("sin(b) = 0", for_letter="b", exactly=True))[1]
    assert "there are more. The whole set, which repeats without end, is b = 2*pi*n or b = 2*pi*n + pi, for every " \
           "whole number n (SymPy solveset)." in out
    assert "ImageSet" not in out


def test_ordinary_readings_keep_all_their_cycles(capsys):
    numbers = np.random.default_rng(3)
    for n in range(30, 70):
        out = said_by(capsys, lambda: sdata.number_list(list(numbers.normal(size=n))).find_spectrum(time_step=0.5))[1]
        assert "; next: " in out and " and " in out.splitlines()[0]  # noise has many cycles: the 3 strongest


def test_ordinary_grids_get_no_hint_about_rows_or_order(capsys):
    numbers = np.random.default_rng(4)
    for n in range(30):
        tall = [sdata.number_grid(numbers.normal(size=(3 + n % 5, 1 + n % 3))) for _ in range(2)]
        assert "Note" not in said_by(capsys, lambda: tall[0].find_angles_to(tall[1]))[1]
        in_order = sdata.number_grid(np.diag(np.sort(numbers.uniform(1, 9, 2 + n % 5))[::-1]))
        out = said_by(capsys, lambda: in_order.break_down(test_method="diagonal form"))[1]
        assert "The eigenvalues in D" not in out


def test_a_stop_without_even_times_is_always_in_the_table(capsys):
    for n in range(1, 31):
        table, out = said_by(capsys, lambda: sdata.find_path_over_time(
            "dy/dt = 2", at_start={"y": 0}, between=[0, 100], stop_when=f"y >= {n / 3}"))
        assert "not in the table" not in out
        assert table.as_pandas()["y"].iloc[-1] == pytest.approx(n / 3)


@pytest.mark.parametrize("inside", ["0*t", "floor(t) - 2", "(t - 3)**2", "t**2 + 1"])
def test_a_formula_that_stays_at_0_or_only_touches_it_is_no_switch(capsys, inside):
    """floor(t) - 2 is 0 all the way from 2 to 3: only the place where it reaches 0 is found, none on the way."""
    from simplydata._calculus import _switches

    found = sorted(_switches(f"-v + heaviside({inside})", "t", None, 0.0, 10.0))
    assert found == pytest.approx([2] if "floor" in inside else [], abs=1e-6)
    out = said_by(capsys, lambda: sdata.find_path_over_time(f"dv/dt = -v + heaviside({inside})", at_start={"v": 0},
                                                            between=[0, 10]))[1]
    assert "the formula switches" not in out
