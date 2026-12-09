"""Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M8): SymPy's matrix steps on grids:
find_staircase_form, do_row_step, do_column_step, find_fact with each of its facts, the new kinds of
check_if_grid_is, the new test_method= values of break_down, take_inverse(modulo=), add_rows and add_columns, each
next to the SymPy (or NumPy and SciPy) code that does the same job."""

from . import Entry

A = "[[1, 2, 3], [4, 5, 6], [7, 8, 10]]"
TWO = "[[1, 2], [3, 4]]"
EXACT_ALSO = "simplydata also prints each step's rows exactly, and undo() takes the step back."


def _row_step(word: str, step: str, call: str, sympy_line: str, numpy_line: str, word_entry=False) -> Entry:
    return Entry(
        word=word,
        option="" if word_entry else f'name="{step}"',
        ours=f"""
            grid = sdata.number_grid({A})
            grid.{word.split('.')[1]}("{step}", {call})
            grid.as_numpy().tolist()
        """,
        code={"NumPy": f"""
            import numpy as np
            g = np.array({A}, dtype=float)
            # {word}("{step}", {call})
            {numpy_line}
        """, "SymPy": f"""
            import sympy as sp
            m = sp.Matrix({A})
            # on an exact grid: {word}("{step}", {call})
            {sympy_line}
        """},
        compare="value",
        tolerance=0.0,
        also=EXACT_ALSO,
    )


def _fact(name: str, call: str, sympy_line: str, rows: str = A, word_entry=False, choices=(), letters="") -> Entry:
    mark = "   # (1)" if choices else ""
    options = f', {call}' if call else ""
    return Entry(
        word="grid.find_fact",
        option="" if word_entry else f'name="{name}"',
        ours=f"""
            grid = sdata.number_grid({rows}, exactly=True)
            str(grid.find_fact("{name}"{options}).as_sympy())
        """,
        code={"SymPy": f"""
            import sympy as sp{letters}
            m = sp.Matrix({rows})
            # grid.find_fact("{name}"{options})
            str({sympy_line}){mark}
        """},
        compare="value",
        choices=choices,
        also="simplydata also refuses a grid that is not square where the fact needs one, and gives decimals on a "
             "grid of numbers (the numbers as exact fractions).",
    )


def _kind(kind: str, rows: str, line: str) -> Entry:
    return Entry(
        word="grid.check_if_grid_is",
        option=f'kind="{kind}"',
        ours=f"""
            grid = sdata.number_grid({rows}, exactly=True)
            grid.check_if_grid_is("{kind}")
        """,
        code={"SymPy": f"""
            import sympy as sp
            m = sp.Matrix({rows})
            # grid.check_if_grid_is("{kind}")
            bool({line})
        """},
        compare="value",
        also="simplydata also says what the kind means; a grid that is not square is none of the kinds that need "
             "one; on a grid of numbers the cells are read with NumPy and SciPy, or as exact fractions by SymPy.",
    )


KINDS = [
    ("positive semidefinite", "[[1, 1], [1, 1]]", "m.is_positive_semidefinite"),
    ("negative definite", "[[-2, 1], [1, -2]]", "m.is_negative_definite"),
    ("negative semidefinite", "[[-1, -1], [-1, -1]]", "m.is_negative_semidefinite"),
    ("mixed signs", "[[1, 2], [2, 1]]", "m.is_indefinite"),
    ("diagonalizable", "[[1, 1], [0, 1]]", "m.is_diagonalizable()"),
    ("power becomes zero", "[[0, 1, 2], [0, 0, 3], [0, 0, 0]]", "m.is_nilpotent()"),
    ("anti-symmetric", "[[0, 2], [-2, 0]]", "m.is_anti_symmetric()"),
    ("square", "[[1, 2, 3], [4, 5, 6]]", "m.is_square"),
    ("all zeros", "[[0, 0], [0, 0]]", "m.is_zero_matrix"),
    ("identity", "[[1, 0], [0, 1]]", "m.is_Identity"),
    ("almost upper triangle", "[[1, 2, 3], [4, 5, 6], [0, 7, 8]]", "m.is_upper_hessenberg"),
    ("almost lower triangle", "[[1, 2, 0], [4, 5, 6], [7, 8, 9]]", "m.is_lower_hessenberg"),
    ("strongly diagonally dominant", "[[3, 1], [1, 3]]", "m.is_strongly_diagonally_dominant"),
    ("weakly diagonally dominant", "[[2, 2], [1, 3]]", "m.is_weakly_diagonally_dominant"),
    ("staircase form", "[[1, 2, 3], [0, 0, 4]]", "m.is_echelon"),
    ("with letters", '[["a", 1], [0, 1]]', "m.is_symbolic()"),
]

ENTRIES = [
    # ------------------------------------------------------------------ M1: the staircase form
    Entry(
        word="grid.find_staircase_form",
        ours="""
            grid = sdata.number_grid([[1, 2, 3], [4, 5, 6]])
            grid.find_staircase_form().as_numpy().tolist()
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.find_staircase_form()
            m = sp.Matrix([[1, 2, 3], [4, 5, 6]])   # (1)
            m.echelon_form().evalf().tolist()   # (2)
        """},
        compare="value",
        tolerance=0.0,
        choices=("the numbers as exact fractions, exactly as typed (NumPy and SciPy have no row echelon form); a "
                 "step that starts with a number below 1e-12 times the biggest number is said in a note.",
                 "the plain row echelon form unless reduced=True asks for the reduced one.",),
        also="simplydata also prints the pivot columns and the rank, and works on an exact grid with letters.",
    ),
    Entry(
        word="grid.find_staircase_form", option="reduced=",
        ours="""
            grid = sdata.number_grid([[1, 2, 3], [4, 5, 6]], exactly=True)
            str(grid.find_staircase_form(reduced=True).as_sympy())
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.find_staircase_form(reduced=True)
            form, pivots = sp.Matrix([[1, 2, 3], [4, 5, 6]]).rref()
            str(form)
        """},
        compare="value",
        also="simplydata also prints the pivot columns (counting from 0, as SymPy rref gives them) and the rank.",
    ),
    Entry(
        word="grid.find_staircase_form", option="together_with=",
        ours="""
            grid = sdata.number_grid([[1, 2], [3, 4]], exactly=True)
            found = grid.find_staircase_form(reduced=True, together_with=[5, 6])
            str(found["right side"].as_sympy())
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.find_staircase_form(reduced=True, together_with=[5, 6])
            form, right = sp.Matrix([[1, 2], [3, 4]]).rref_rhs(sp.Matrix([5, 6]))
            str(right)
        """},
        compare="value",
        also="simplydata also gives the staircase form in the same dict, and says that together_with= needs "
             "reduced=True.",
    ),
    # ------------------------------------------------------------------ M2: row and column steps
    _row_step("grid.do_row_step", "add", "row=2, times=-7, of_row=0",
              "m.elementary_row_op('n->n+km', row=2, k=-7, row2=0).evalf().tolist()",
              "g[2] = g[2] + -7 * g[0]\ng.tolist()".replace("\n", "\n            "), word_entry=True),
    _row_step("grid.do_row_step", "swap", "rows=[0, 2]",
              "m.elementary_row_op('n<->m', row1=0, row2=2).evalf().tolist()", "g[[2, 1, 0]].tolist()"),
    _row_step("grid.do_row_step", "multiply", "row=1, by=0.5",
              "m.elementary_row_op('n->kn', row=1, k=sp.Rational(1, 2)).evalf().tolist()",
              "g[1] = g[1] * 0.5\ng.tolist()".replace("\n", "\n            ")),
    _row_step("grid.do_row_step", "reorder", "order=[2, 0, 1]",
              "m.permute_rows([2, 0, 1]).evalf().tolist()", "g[[2, 0, 1]].tolist()"),
    _row_step("grid.do_column_step", "add", "column=1, times=2, of_column=0",
              "m.elementary_col_op('n->n+km', col=1, k=2, col2=0).evalf().tolist()",
              "g[:, 1] = g[:, 1] + 2 * g[:, 0]\ng.tolist()".replace("\n", "\n            "), word_entry=True),
    _row_step("grid.do_column_step", "swap", "columns=[1, 2]",
              "m.elementary_col_op('n<->m', col1=1, col2=2).evalf().tolist()", "g[:, [0, 2, 1]].tolist()"),
    _row_step("grid.do_column_step", "multiply", "column=2, by=-1",
              "m.elementary_col_op('n->kn', col=2, k=-1).evalf().tolist()",
              "g[:, 2] = g[:, 2] * -1\ng.tolist()".replace("\n", "\n            ")),
    _row_step("grid.do_column_step", "reorder", "order=[1, 2, 0]",
              "m.permute_cols([1, 2, 0]).evalf().tolist()", "g[:, [1, 2, 0]].tolist()"),
    # ------------------------------------------------------------------ M3: the facts of a grid
    _fact("adjugate", "", "m.adjugate()", word_entry=True),
    _fact("cofactors", "", "m.cofactor_matrix()"),
    _fact("cofactor", "row=0, column=1", "m.cofactor(0, 1)"),
    _fact("minor", "row=1, column=1", "m.minor(1, 1)"),
    _fact("minor grid", "row=0, column=2", "m.minor_submatrix(0, 2)"),
    _fact("characteristic polynomial", "", "m.charpoly(sp.Symbol('x')).as_expr()", rows=TWO,
          choices=("the letter x (SymPy's own lambda is a Python word), or t, s, u or z when the grid has an x.",)),
    _fact("row space", "", "sp.Matrix.vstack(*m.rowspace())"),
    _fact("unit length", "", "m.normalized()", rows="[[3], [4]]"),
    _fact("jacobian", "", "m.jacobian([x, y])", rows='[["x*y"], ["x + y"]]',
          choices=("without letters=, every letter of the grid in the order of their names.",),
          letters="\n            x, y = sp.symbols(\"x y\")"),
    Entry(
        word="grid.find_fact", option='name="left eigenvectors"',
        ours=f"""
            grid = sdata.number_grid({TWO}, exactly=True)
            table = grid.find_fact("left eigenvectors")
            sorted(table.get_column("eigenvalue").as_numpy().tolist())
        """,
        code={"SymPy": f"""
            import sympy as sp
            m = sp.Matrix({TWO})
            # grid.find_fact("left eigenvectors")
            sorted(float(value) for value, times, rows in m.left_eigenvects())
        """},
        compare="value",
        tolerance=1e-15,
        also="simplydata also gives each eigenvalue and left eigenvector exactly, as text, in the same table.",
    ),
    # ------------------------------------------------------------------ M4: the kinds of grid
    Entry(
        word="grid.check_if_grid_is", option='kind="positive definite"',
        ours="""
            grid = sdata.number_grid([[2, 0.5], [0.5, 1]])
            grid.check_if_grid_is("positive definite")
        """,
        code={"SciPy": """
            import numpy as np
            from scipy import linalg
            # grid.check_if_grid_is("positive definite")
            g = np.array([[2, 0.5], [0.5, 1]])
            e = linalg.eigvalsh((g + g.T) / 2)   # (1)
            bool(np.all(e > len(e) * np.finfo(float).eps * np.abs(e).max()))   # (2)
        """, "SymPy": """
            import sympy as sp
            # on an exact grid: grid.check_if_grid_is("positive definite")
            m = sp.Matrix([[2, sp.Rational(1, 2)], [sp.Rational(1, 2), 1]])
            bool(m.is_positive_definite)
        """},
        compare="value",
        choices=("the eigenvalues of the symmetric part (grid + its transpose) / 2, as SymPy defines the definite "
                 "kinds for a grid that is not symmetric.",
                 "an eigenvalue within n x machine epsilon x the biggest eigenvalue size of 0 counts as 0 (NumPy "
                 "matrix_rank's tolerance); within= sets another.",),
        also="simplydata also prints the smallest and biggest eigenvalue and the tolerance, and gives SymPy's exact "
             "answer on an exact grid with letters.",
    ),
    *[_kind(kind, rows, line) for kind, rows, line in KINDS],
    # ------------------------------------------------------------------ M5: three more decompositions
    Entry(
        word="grid.break_down", option='test_method="diagonal form"',
        ours="""
            grid = sdata.number_grid([[2, 0], [1, 3]])
            parts = grid.break_down(test_method="diagonal form")
            sorted(parts["D"].get_part("diagonal").as_numpy().tolist())
        """,
        code={"SciPy": """
            import numpy as np
            from scipy import linalg
            # grid.break_down(test_method="diagonal form")
            w, v = linalg.eig(np.array([[2, 0], [1, 3]], dtype=float))   # (1)
            sorted(w.real.tolist())
        """, "SymPy": """
            import sympy as sp
            # on an exact grid: grid.break_down(test_method="diagonal form")
            p, d = sp.Matrix([[2, 0], [1, 3]]).diagonalize()
            sorted(float(v) for v in d.diagonal())
        """},
        compare="value",
        tolerance=1e-14,
        choices=("on a grid of numbers SciPy linalg.eig: the eigenvectors of length 1 in P, in SciPy's order; a "
                 "grid with complex eigenvalues or too few eigenvectors is refused.",),
        also="simplydata also refuses a grid that is not diagonalizable, and gives SymPy's exact P and D on an exact "
             "grid.",
    ),
    Entry(
        word="grid.break_down", option='test_method="rank"',
        ours=f"""
            grid = sdata.number_grid({A})
            parts = grid.break_down(test_method="rank")
            parts["C"].as_numpy().tolist() + parts["F"].as_numpy().tolist()
        """,
        code={"SymPy": f"""
            import sympy as sp
            # grid.break_down(test_method="rank")
            c, f = sp.Matrix({A}).rank_decomposition()   # (1)
            c.evalf().tolist() + f.evalf().tolist()
        """},
        compare="value",
        tolerance=1e-15,
        choices=("the numbers as exact fractions, so the rank and the staircase have no rounding.",),
    ),
    Entry(
        word="grid.break_down", option='test_method="two diagonals"',
        ours="""
            grid = sdata.number_grid([[4, 1, 0], [1, 3, 1], [0, 1, 2]])
            parts = grid.break_down(test_method="two diagonals")
            parts["B"].as_numpy().tolist()
        """,
        code={"SymPy": """
            import numpy as np
            import sympy as sp
            # grid.break_down(test_method="two diagonals")
            m = sp.Matrix([[4.0, 1, 0], [1, 3, 1], [0, 1, 2]])   # (1)
            u, b, vt = m.bidiagonal_decomposition()
            np.triu(np.tril(np.array(b.tolist(), dtype=float), 1)).tolist()   # (2)
        """},
        compare="value",
        tolerance=1e-12,
        choices=("SymPy bidiagonal_decomposition on the decimals (exact square roots grow too fast; NumPy and SciPy "
                 "have no bidiagonal form).",
                 "rounding left outside the two diagonals (about 1e-16) is set to 0.",),
    ),
    # ------------------------------------------------------------------ M6: the inverse modulo a number
    Entry(
        word="grid.take_inverse", option="modulo=",
        ours="""
            grid = sdata.number_grid([[3, 3], [2, 5]])
            grid.take_inverse(modulo=26)
            grid.as_numpy().tolist()
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.take_inverse(modulo=26)
            sp.Matrix([[3, 3], [2, 5]]).inv_mod(26).tolist()
        """},
        compare="value",
        tolerance=0.0,
        also="simplydata also says why a grid has no inverse modulo the number (its determinant shares a factor "
             "with it).",
    ),
    # ------------------------------------------------------------------ M8: rows and columns put in
    Entry(
        word="grid.add_rows",
        ours="""
            grid = sdata.number_grid([[1, 2], [5, 6]])
            grid.add_rows([[7, 8]])
            grid.as_numpy().tolist()
        """,
        code={"NumPy": """
            import numpy as np
            g = np.array([[1, 2], [5, 6]])
            # grid.add_rows([[7, 8]])
            np.insert(g, len(g), [[7, 8]], axis=0).tolist()   # (1)
        """},
        compare="value",
        tolerance=0.0,
        choices=("without before_row=, the new rows go at the end.",),
        also="simplydata also turns whole numbers into decimals when a decimal comes in (NumPy insert would cut it).",
    ),
    Entry(
        word="grid.add_rows", option="before_row=",
        ours="""
            grid = sdata.number_grid([[1, 2], [5, 6]], exactly=True)
            grid.add_rows([[3, "a"]], before_row=1)
            str(grid.as_sympy())
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.add_rows([[3, "a"]], before_row=1), on an exact grid
            m = sp.Matrix([[1, 2], [5, 6]])
            str(m.row_insert(1, sp.Matrix([[3, sp.Symbol("a")]])))
        """},
        compare="value",
    ),
    Entry(
        word="grid.add_columns",
        ours="""
            grid = sdata.number_grid([[1, 2], [3, 4]])
            grid.add_columns([[9, 9]])
            grid.as_numpy().tolist()
        """,
        code={"NumPy": """
            import numpy as np
            g = np.array([[1, 2], [3, 4]])
            # grid.add_columns([[9, 9]])
            np.insert(g, [2], [[9], [9]], axis=1).tolist()   # (1)
        """},
        compare="value",
        tolerance=0.0,
        choices=("without before_column=, the new columns go at the right.",),
        also="simplydata also reads each inner list as one column, from the top down.",
    ),
    Entry(
        word="grid.add_columns", option="before_column=",
        ours="""
            grid = sdata.number_grid([[1, 2], [3, 4]], exactly=True)
            grid.add_columns([["1/2", "b"]], before_column=0)
            str(grid.as_sympy())
        """,
        code={"SymPy": """
            import sympy as sp
            # grid.add_columns([["1/2", "b"]], before_column=0), on an exact grid
            m = sp.Matrix([[1, 2], [3, 4]])
            str(m.col_insert(0, sp.Matrix([sp.Rational(1, 2), sp.Symbol("b")])))
        """},
        compare="value",
    ),
]
