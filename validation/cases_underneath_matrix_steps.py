"""Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M8): SymPy's matrix steps on grids made from real
data, against NumPy, SciPy, SymPy directly and base R.

cases_underneath.py loads this file and adds cases(Case) to the study. The grids are the correlations of Fisher's
iris measurements (4 x 4, symmetric with positive eigenvalues) and blocks of the monthly AirPassengers counts (whole
numbers). Each word is checked against an independent answer where one exists: the staircase form and the row
space by their definition (the rank, the solution of the equations), the adjugate as det times the inverse (NumPy,
R det() * solve()), the characteristic polynomial against the eigenvalues (NumPy poly), the kinds of grid against
the eigenvalues (NumPy eigvalsh, R eigen()), the bidiagonal form against the singular values (NumPy, R svd()), and
the row steps and inserted rows against NumPy and R indexing, rbind() and cbind(). The Jacobian takes formulas with
letters, so it has no data by nature: it is checked against the slopes worked out by hand.
"""

from __future__ import annotations

import textwrap

IRIS = '["Sepal.Length", "Sepal.Width", "Petal.Length", "Petal.Width"]'
IRIS_R = "cor(cbind(Sepal.Length, Sepal.Width, Petal.Length, Petal.Width))"
CORR = f"data[{IRIS}].corr().to_numpy()"
AP = 'np.asarray(data["passengers"]).reshape(12, 12)'
AP_R = "matrix(as.numeric(passengers), nrow = 12, byrow = TRUE)"
CELLS = "{f'cell {i + 1}': float(v) for i, v in enumerate(np.ravel(found))}"


def _code(*parts: str) -> str:
    return "\n".join(textwrap.dedent(p).strip("\n") for p in parts if p)


def cases(Case):
    def real(word, title, dataset, ours, parent, label, option="", tolerance=1e-12, r="", r_tolerance=1e-9,
             r_packages=()):
        return Case(word, title, dataset, "real data", ours=_code(ours), parent=_code(parent), parent_label=label,
                    parent_tolerance=tolerance, r=_code(r), r_tolerance=r_tolerance, option=option,
                    r_packages=r_packages)

    def kind(name, title, dataset, grid, parent, label, r=""):
        return real("grid.check_if_grid_is", title, dataset,
                    f"""
                        grid = sdata.number_grid(({grid}).tolist())
                        {{"answer": float(grid.check_if_grid_is("{name}"))}}
                    """, f"""
                        g = np.asarray({grid}, dtype=float)
                        {{"answer": float({parent})}}
                    """, label, option=f'kind="{name}"', tolerance=0.0, r=r, r_tolerance=0.0)

    def row_step(word, name, call, numpy_line, r=""):
        return real(word, f'{name}: {word.split(".")[1]}("{name}", {call}) on AirPassengers\' first 3 years x 3 '
                    "months", "AirPassengers",
                    f"""
                        grid = sdata.number_grid({AP}[:3, :3].tolist())
                        grid.{word.split('.')[1]}("{name}", {call})
                        found = grid.as_numpy()
                        {CELLS}
                    """, f"""
                        g = {AP}[:3, :3].astype(float)
                        found = {numpy_line}
                        {CELLS}
                    """, "NumPy indexing and arithmetic", option="" if name == "add" else f'name="{name}"',
                    tolerance=0.0, r=r, r_tolerance=0.0)

    def fact(name, call, title, dataset, grid, parent, label, r="", tolerance=1e-12):
        options = f", {call}" if call else ""
        return real("grid.find_fact", title, dataset,
                    f"""
                        grid = sdata.number_grid(({grid}).tolist())
                        found = grid.find_fact("{name}"{options})
                        found = found.as_numpy() if hasattr(found, "as_numpy") else found
                        {CELLS}
                    """, f"""
                        g = np.asarray({grid}, dtype=float)
                        found = {parent}
                        {CELLS}
                    """, label, option="" if name == "adjugate" else f'name="{name}"', tolerance=tolerance, r=r)

    staircase_r = f"""
        g <- {AP_R}[1:3, 1:4]
        f <- pracma::rref(g)
        found <- as.vector(t(f))
        setNames(as.list(found), paste("cell", seq_along(found)))
    """
    return [
        # ---------------------------------------------------------------- M1: the staircase form
        real("grid.find_staircase_form", "the row echelon form of AirPassengers' first 3 years x 4 months: the "
             "staircase SymPy's elimination gives, with rank 3", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :4].tolist())
                 found = grid.find_staircase_form().as_numpy()
                 {{**{CELLS}, "rank": float(np.count_nonzero(np.any(found != 0, axis=1)))}}
             """, f"""
                 import sympy as sp
                 found = np.array(sp.Matrix({AP}[:3, :4].tolist()).echelon_form().evalf().tolist(), dtype=float)
                 {{**{CELLS}, "rank": float(np.linalg.matrix_rank({AP}[:3, :4]))}}
             """, "SymPy echelon_form, and NumPy matrix_rank for the rank", tolerance=1e-12),
        real("grid.find_staircase_form", "reduced=True: the reduced row echelon form of AirPassengers' first 3 years "
             "x 4 months (pracma::rref in R)", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :4].tolist())
                 found = grid.find_staircase_form(reduced=True).as_numpy()
                 {CELLS}
             """, f"""
                 import sympy as sp
                 found = np.array(sp.Matrix({AP}[:3, :4].tolist()).rref()[0].evalf().tolist(), dtype=float)
                 {CELLS}
             """, "SymPy rref", option="reduced=", r=staircase_r, r_tolerance=1e-9, r_packages=("pracma",)),
        real("grid.find_staircase_form", "together_with=: the right side carried through rref is the solution of "
             "3 equations made from AirPassengers (NumPy linalg.solve, R solve())", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :3].tolist())
                 found = grid.find_staircase_form(reduced=True, together_with={AP}[:3, 3].tolist())
                 found = found["right side"].as_numpy()
                 {CELLS}
             """, f"""
                 found = np.linalg.solve({AP}[:3, :3].astype(float), {AP}[:3, 3].astype(float))
                 {CELLS}
             """, "NumPy linalg.solve (the solution the reduced right side holds)", option="together_with=",
             r=f"""
                 g <- {AP_R}
                 found <- solve(g[1:3, 1:3], g[1:3, 4])
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """),
        # ---------------------------------------------------------------- M2: row and column steps
        row_step("grid.do_row_step", "add", "row=3, times=-2, of_row=1", "np.vstack([g[0], g[1], g[2] - 2 * g[0]])"),
        row_step("grid.do_row_step", "swap", "rows=[1, 3]", "g[[2, 1, 0]]",
                 r=f"""
                     g <- {AP_R}[1:3, 1:3]
                     found <- as.vector(t(g[c(3, 2, 1), ]))
                     setNames(as.list(found), paste("cell", seq_along(found)))
                 """),
        row_step("grid.do_row_step", "multiply", "row=2, by=0.5", "np.vstack([g[0], g[1] * 0.5, g[2]])"),
        row_step("grid.do_row_step", "reorder", "order=[2, 3, 1]", "g[[1, 2, 0]]"),
        row_step("grid.do_column_step", "add", "column=2, times=3, of_column=3",
                 "np.column_stack([g[:, 0], g[:, 1] + 3 * g[:, 2], g[:, 2]])"),
        row_step("grid.do_column_step", "swap", "columns=[1, 2]", "g[:, [1, 0, 2]]",
                 r=f"""
                     g <- {AP_R}[1:3, 1:3]
                     found <- as.vector(t(g[, c(2, 1, 3)]))
                     setNames(as.list(found), paste("cell", seq_along(found)))
                 """),
        row_step("grid.do_column_step", "multiply", "column=1, by=-1", "np.column_stack([-g[:, 0], g[:, 1:]])"),
        row_step("grid.do_column_step", "reorder", "order=[3, 1, 2]", "g[:, [2, 0, 1]]"),
        # ---------------------------------------------------------------- M3: the facts of a grid
        fact("adjugate", "", "the adjugate of the iris correlations is their determinant times their inverse",
             "iris", CORR, "np.linalg.det(g) * np.linalg.inv(g)", "NumPy det times inv (the definition)",
             r=f"""
                 c <- {IRIS_R}
                 found <- as.vector(t(det(c) * solve(c)))
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """),
        fact("cofactors", "", "the cofactors of the iris correlations: the adjugate turned round", "iris", CORR,
             "(np.linalg.det(g) * np.linalg.inv(g)).T", "NumPy det times inv, transposed"),
        fact("cofactor", "row=1, column=2", "the cofactor of row 1, column 2 of the iris correlations", "iris", CORR,
             "[-np.linalg.det(np.delete(np.delete(g, 0, axis=0), 1, axis=1))]",
             "NumPy det of the grid without row 1 and column 2, with the sign (-1)**(1 + 2)"),
        fact("minor", "row=3, column=3", "the minor of row 3, column 3 of the iris correlations", "iris", CORR,
             "[np.linalg.det(np.delete(np.delete(g, 2, axis=0), 2, axis=1))]",
             "NumPy det of the grid without row 3 and column 3",
             r=f"""
                 c <- {IRIS_R}
                 list(`cell 1` = det(c[-3, -3]))
             """),
        fact("minor grid", "row=2, column=4", "the grid left of the iris correlations without row 2 and column 4",
             "iris", CORR, "np.delete(np.delete(g, 1, axis=0), 3, axis=1)", "NumPy delete"),
        real("grid.find_fact", "the characteristic polynomial of the iris correlations has their eigenvalues as roots "
             "(NumPy poly, R eigen())", "iris",
             f"""
                 grid = sdata.number_grid({CORR}.tolist())
                 poly = grid.find_fact("characteristic polynomial")
                 {{"at x = 0.5": poly.find_value_at(x=0.5), "at x = 2": poly.find_value_at(x=2)}}
             """, f"""
                 coefficients = np.poly(np.linalg.eigvalsh({CORR}))
                 {{"at x = 0.5": np.polyval(coefficients, 0.5), "at x = 2": np.polyval(coefficients, 2)}}
             """, "NumPy poly of the eigenvalues (NumPy eigvalsh)", option='name="characteristic polynomial"',
             tolerance=1e-12,
             r=f"""
                 e <- eigen({IRIS_R})$values
                 list(`at x = 0.5` = prod(0.5 - e), `at x = 2` = prod(2 - e))
             """),
        real("grid.find_fact", "the row space of AirPassengers' first 3 years x 4 months has as many rows as the rank, "
             "and the same rows as SymPy rowspace", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :4].tolist())
                 found = grid.find_fact("row space").as_numpy()
                 {{**{CELLS}, "rows": float(found.shape[0])}}
             """, f"""
                 import sympy as sp
                 found = np.array(sp.Matrix.vstack(*sp.Matrix({AP}[:3, :4].tolist()).rowspace()).tolist(), dtype=float)
                 {{**{CELLS}, "rows": float(np.linalg.matrix_rank({AP}[:3, :4]))}}
             """, "SymPy rowspace, and NumPy matrix_rank for the number of rows", option='name="row space"'),
        real("grid.find_fact", "the left eigenvectors of AirPassengers' first 2 years x 2 months: their eigenvalues "
             "are the grid's (NumPy eigvals, R eigen())", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:2, :2].tolist())
                 table = grid.find_fact("left eigenvectors")
                 low, high = sorted(table.get_column("eigenvalue").as_numpy().tolist())
                 {{"smaller": low, "bigger": high}}
             """, f"""
                 low, high = sorted(np.linalg.eigvals({AP}[:2, :2].T.astype(float)).real)
                 {{"smaller": low, "bigger": high}}
             """, "NumPy eigvals of the grid turned round (a left eigenvector of the grid is a right one of its "
                  "transpose)", option='name="left eigenvectors"',
             r=f"""
                 e <- sort(eigen(t({AP_R}[1:2, 1:2]))$values)
                 list(smaller = e[1], bigger = e[2])
             """),
        fact("unit length", "", "the iris correlations of sepal length, scaled to length 1", "iris",
             f"{CORR}[:, :1]", "g / np.sqrt((g ** 2).sum())", "NumPy: the column over its length",
             r=f"""
                 v <- {IRIS_R}[, 1]
                 found <- v / sqrt(sum(v^2))
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """),
        Case("grid.find_fact", "jacobian: the slopes of (x*y, x + y**2) by x and y are [[y, x], [1, 2*y]], at "
             "x = 2, y = 3", "closed form (no data)", "closed form", option='name="jacobian"',
             ours=_code("""
                 grid = sdata.number_grid([["x*y"], ["x + y**2"]], exactly=True)
                 found = grid.find_fact("jacobian", letters=["x", "y"]).find_value_at(x=2, y=3).as_numpy()
                 {f"cell {i + 1}": float(v) for i, v in enumerate(np.ravel(found))}
             """),
             published={"cell 1": (3.0, 0.0, "worked out by hand: d(x*y)/dx = y"),
                        "cell 2": (2.0, 0.0, "worked out by hand: d(x*y)/dy = x"),
                        "cell 3": (1.0, 0.0, "worked out by hand: d(x + y**2)/dx = 1"),
                        "cell 4": (6.0, 0.0, "worked out by hand: d(x + y**2)/dy = 2*y")},
             parent=_code("""
                 import sympy as sp
                 x, y = sp.symbols("x y")
                 slopes = sp.Matrix([x * y, x + y**2]).jacobian([x, y]).subs({x: 2, y: 3})
                 found = np.array(slopes.tolist(), dtype=float)
                 {f"cell {i + 1}": float(v) for i, v in enumerate(np.ravel(found))}
             """), parent_label="SymPy jacobian", parent_tolerance=0.0),
        # ---------------------------------------------------------------- M4: the kinds of grid
        kind("positive definite", "the iris correlations are positive definite (every eigenvalue above 0)", "iris",
             CORR, "np.all(np.linalg.eigvalsh(g) > 0)", "NumPy eigvalsh: every eigenvalue above 0",
             r=f"list(answer = as.numeric(all(eigen({IRIS_R})$values > 0)))"),
        kind("positive semidefinite", "the iris correlations are positive semidefinite", "iris", CORR,
             "np.all(np.linalg.eigvalsh(g) >= 0)", "NumPy eigvalsh: no eigenvalue below 0"),
        kind("negative definite", "minus the iris correlations is negative definite", "iris", f"-{CORR}",
             "np.all(np.linalg.eigvalsh(g) < 0)", "NumPy eigvalsh: every eigenvalue below 0",
             r=f"list(answer = as.numeric(all(eigen(-{IRIS_R})$values < 0)))"),
        kind("negative semidefinite", "minus the iris correlations is negative semidefinite", "iris", f"-{CORR}",
             "np.all(np.linalg.eigvalsh(g) <= 0)", "NumPy eigvalsh: no eigenvalue above 0"),
        kind("mixed signs", "the iris correlations minus 0.5 on the diagonal are indefinite (eigenvalues of both "
             "signs)", "iris", f"{CORR} - 0.5 * np.eye(4)",
             "np.any(np.linalg.eigvalsh(g) > 0) and np.any(np.linalg.eigvalsh(g) < 0)",
             "NumPy eigvalsh: eigenvalues of both signs",
             r=f"e <- eigen({IRIS_R} - 0.5 * diag(4))$values\nlist(answer = as.numeric(any(e > 0) && any(e < 0)))"),
        kind("diagonalizable", "the iris correlations are diagonalizable (a symmetric grid always is)", "iris", CORR,
             "np.linalg.cond(np.linalg.eig(g)[1]) < 1e8",
             "NumPy eig: the eigenvectors have an inverse (condition number below 1e8)"),
        kind("power becomes zero", "the part of AirPassengers' first 3 years x 3 months above the diagonal is "
             "nilpotent (a power of it becomes zero)",
             "AirPassengers", f"np.triu({AP}[:3, :3], 1)", "not np.any(np.linalg.matrix_power(g, 3))",
             "NumPy matrix_power: its cube is all zeros"),
        kind("anti-symmetric", "AirPassengers' first 3 years x 3 months minus its transpose is anti-symmetric",
             "AirPassengers", f"{AP}[:3, :3] - {AP}[:3, :3].T", "np.array_equal(g, -g.T)",
             "NumPy array_equal of the grid and minus its transpose"),
        kind("square", "AirPassengers' first 3 years x 4 months is not square", "AirPassengers", f"{AP}[:3, :4]",
             "g.shape[0] == g.shape[1]", "NumPy shape"),
        kind("all zeros", "AirPassengers' first 3 years x 3 months is not all zeros", "AirPassengers",
             f"{AP}[:3, :3]", "not np.any(g)", "NumPy any"),
        kind("identity", "the iris correlations are not the identity", "iris", CORR, "np.array_equal(g, np.eye(4))",
             "NumPy array_equal with eye"),
        kind("almost upper triangle", "the Hessenberg form of the iris correlations (SciPy hessenberg) is upper "
             "Hessenberg", "iris", f"__import__('scipy.linalg').linalg.hessenberg({CORR})",
             "not np.any(np.tril(g, -2))", "NumPy tril: zeros below the first diagonal under the main one"),
        kind("almost lower triangle", "the Hessenberg form of the iris correlations, turned round, is lower Hessenberg",
             "iris", f"__import__('scipy.linalg').linalg.hessenberg({CORR}).T", "not np.any(np.triu(g, 2))",
             "NumPy triu: zeros above the first diagonal over the main one"),
        kind("strongly diagonally dominant", "the iris correlations plus 2 on the diagonal are strongly diagonally "
             "dominant", "iris", f"{CORR} + 2 * np.eye(4)",
             "np.all(2 * np.abs(np.diag(g)) > np.abs(g).sum(axis=1))",
             "NumPy: each diagonal number bigger in size than the rest of its row"),
        kind("weakly diagonally dominant", "the iris correlations are not weakly diagonally dominant", "iris", CORR,
             "np.all(2 * np.abs(np.diag(g)) >= np.abs(g).sum(axis=1))",
             "NumPy: each diagonal number at least as big in size as the rest of its row"),
        kind("staircase form", "AirPassengers' first 3 years x 4 months is not in row echelon form",
             "AirPassengers", f"{AP}[:3, :4]", "__import__('sympy').Matrix(g.tolist()).is_echelon",
             "SymPy is_echelon"),
        kind("with letters", "the iris correlations hold no letters", "iris", CORR, "False",
             "a grid of numbers holds no letters"),
        # ---------------------------------------------------------------- M5: three more decompositions
        real("grid.break_down", 'test_method="diagonal form": D holds the eigenvalues of the iris correlations',
             "iris",
             f"""
                 parts = sdata.number_grid({CORR}.tolist()).break_down(test_method="diagonal form")
                 p, d = parts["P"].as_numpy(), parts["D"].as_numpy()
                 values = sorted(np.diag(d).tolist())
                 {{**{{f"eigenvalue {{i + 1}}": v for i, v in enumerate(values)}},
                   "P D P^-1 back to the grid": float(np.abs(p @ d @ np.linalg.inv(p) - {CORR}).max() < 1e-12)}}
             """, f"""
                 values = np.linalg.eigvalsh({CORR})
                 {{**{{f"eigenvalue {{i + 1}}": v for i, v in enumerate(values)}}, "P D P^-1 back to the grid": 1.0}}
             """, "NumPy eigvalsh", option='test_method="diagonal form"', tolerance=1e-12,
             r=f"""
                 e <- sort(eigen({IRIS_R})$values)
                 c(setNames(as.list(e), paste("eigenvalue", 1:4)), list(`P D P^-1 back to the grid` = 1))
             """),
        real("grid.break_down", 'test_method="rank": C times F gives AirPassengers\' first 3 years x 4 months back, '
             "and C has the rank's columns", "AirPassengers",
             f"""
                 parts = sdata.number_grid({AP}[:3, :4].tolist()).break_down(test_method="rank")
                 c, f = parts["C"].as_numpy(), parts["F"].as_numpy()
                 found = c @ f
                 {{**{CELLS}, "columns of C": float(c.shape[1])}}
             """, f"""
                 found = {AP}[:3, :4].astype(float)
                 {{**{CELLS}, "columns of C": float(np.linalg.matrix_rank(found))}}
             """, "the grid itself, and NumPy matrix_rank", option='test_method="rank"', tolerance=1e-12),
        real("grid.break_down", 'test_method="two diagonals": B has the singular values of the iris correlations',
             "iris",
             f"""
                 parts = sdata.number_grid({CORR}.tolist()).break_down(test_method="two diagonals")
                 found = np.linalg.svd(parts["B"].as_numpy(), compute_uv=False)
                 {CELLS}
             """, f"""
                 found = np.linalg.svd({CORR}, compute_uv=False)
                 {CELLS}
             """, "NumPy svd of the grid (U and Vt keep the singular values)", option='test_method="two diagonals"',
             tolerance=1e-12,
             r=f"""
                 found <- svd({IRIS_R})$d
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """),
        # ---------------------------------------------------------------- M6: the inverse modulo a number
        real("grid.take_inverse", "modulo=29: the inverse of AirPassengers' first 2 years x 2 months modulo 29; the "
             "grid times it is the identity modulo 29", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:2, :2].tolist())
                 grid.take_inverse(modulo=29)
                 found = grid.as_numpy()
                 {{**{CELLS}, "identity": float(np.array_equal(({AP}[:2, :2] @ found) % 29, np.eye(2)))}}
             """, f"""
                 import sympy as sp
                 found = np.array(sp.Matrix({AP}[:2, :2].tolist()).inv_mod(29).tolist(), dtype=float)
                 {{**{CELLS}, "identity": 1.0}}
             """, "SymPy inv_mod", option="modulo=", tolerance=0.0),
        # ---------------------------------------------------------------- M8: rows and columns put in
        real("grid.add_rows", "the fourth year of AirPassengers added under the first three (R rbind())",
             "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :3].tolist())
                 grid.add_rows({AP}[3:4, :3].tolist())
                 found = grid.as_numpy()
                 {CELLS}
             """, f"""
                 found = np.vstack([{AP}[:3, :3], {AP}[3:4, :3]])
                 {CELLS}
             """, "NumPy vstack", tolerance=0.0,
             r=f"""
                 g <- {AP_R}
                 found <- as.vector(t(rbind(g[1:3, 1:3], g[4, 1:3])))
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """, r_tolerance=0.0),
        real("grid.add_rows", "before_row=2: the fourth year of AirPassengers put between the first two",
             "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :3].tolist())
                 grid.add_rows({AP}[3:4, :3].tolist(), before_row=2)
                 found = grid.as_numpy()
                 {CELLS}
             """, f"""
                 found = np.insert({AP}[:3, :3], 1, {AP}[3, :3], axis=0)
                 {CELLS}
             """, "NumPy insert", option="before_row=", tolerance=0.0,
             r=f"""
                 g <- {AP_R}
                 found <- as.vector(t(rbind(g[1, 1:3], g[4, 1:3], g[2:3, 1:3])))
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """, r_tolerance=0.0),
        real("grid.add_columns", "the fourth month of AirPassengers added right of the first three (R cbind())",
             "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :3].tolist())
                 grid.add_columns([{AP}[:3, 3].tolist()])
                 found = grid.as_numpy()
                 {CELLS}
             """, f"""
                 found = np.column_stack([{AP}[:3, :3], {AP}[:3, 3]])
                 {CELLS}
             """, "NumPy column_stack", tolerance=0.0,
             r=f"""
                 g <- {AP_R}
                 found <- as.vector(t(cbind(g[1:3, 1:3], g[1:3, 4])))
                 setNames(as.list(found), paste("cell", seq_along(found)))
             """, r_tolerance=0.0),
        real("grid.add_columns", "before_column=1: the fourth month of AirPassengers put first", "AirPassengers",
             f"""
                 grid = sdata.number_grid({AP}[:3, :3].tolist())
                 grid.add_columns([{AP}[:3, 3].tolist()], before_column=1)
                 found = grid.as_numpy()
                 {CELLS}
             """, f"""
                 found = np.insert({AP}[:3, :3], 0, {AP}[:3, 3], axis=1)
                 {CELLS}
             """, "NumPy insert", option="before_column=", tolerance=0.0),
    ]
