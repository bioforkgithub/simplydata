"""NumPy gaps (2026-12-06; design proposals.md, decisions J1-J13 under the owner's standing approval): the options
existing number words take with a sibling's name and meaning, NumPy's own files, the words of the gaps batches, each
next to the same job in NumPy itself (Harris et al. 2020, Array programming with NumPy, Nature 585, 357-362,
doi:10.1038/s41586-020-2649-2) or SciPy (Virtanen et al. 2020, SciPy 1.0, Nature Methods 17, 261-272,
doi:10.1038/s41592-019-0686-2)."""

from . import Entry

SAID = "simplydata also says in a sentence what it did and which NumPy call did it."

ENTRIES = [
    # ---------------------------------------------------------------- B2: options a sibling already has
    Entry(
        word="nums.find_average", option="weights=",
        ours="""
            numbers = sdata.number_list([12, None, 9, 20, 14])
            numbers.find_average(weights=[1, 2, 1, 3, 2])
        """,
        code={"NumPy": """
            import numpy as np
            values = np.array([12, np.nan, 9, 20, 14])
            weights = np.array([1, 2, 1, 3, 2])
            keep = ~np.isnan(values) & ~np.isnan(weights)
            # find_average(weights=[1, 2, 1, 3, 2])
            np.average(values[keep], weights=weights[keep])   # (1)
        """},
        compare="value", tolerance=1e-12,
        choices=("a number or a weight that is empty is left out, and the sentence says how many; NumPy's np.average "
                 "would give nan.",),
        also="The same meaning as table.find_average_of(weights=); a weight below 0, or weights that add up to 0, stop "
             "with advice. " + SAID,
    ),
    Entry(
        word="nums.convolve_with", option="flip=",
        ours="""
            numbers = sdata.number_list([1, 2, 3, 0, 5])
            numbers.convolve_with([0, 1, 0.5], flip=False, keep="overlap")
        """,
        code={"NumPy": """
            import numpy as np
            # convolve_with([0, 1, 0.5], flip=False, keep="overlap")
            np.correlate([1, 2, 3, 0, 5], [0, 1, 0.5], mode="valid")
        """},
        compare="value", tolerance=1e-12,
        also="simplydata runs SciPy signal.correlate, which gives the same numbers as np.correlate; flip=False has the "
             "meaning it has on grid.convolve_with. " + SAID,
    ),
    Entry(
        word="nums.turn_into_yes_or_no", option="within=",
        ours="""
            numbers = sdata.number_list([1.0, 2.0005, 3.0, None])
            numbers.turn_into_yes_or_no(is_equal_to=[1.0, 2.0, 3.1, 4.0], within=0.001)
        """,
        code={"NumPy": """
            import numpy as np
            values = np.array([1.0, 2.0005, 3.0, np.nan])
            # turn_into_yes_or_no(is_equal_to=[1.0, 2.0, 3.1, 4.0], within=0.001)
            np.isclose(values, [1.0, 2.0, 3.1, 4.0], rtol=0, atol=0.001)   # (1)
        """},
        compare="value", tolerance=0.0,
        choices=("within= is the difference allowed (atol), with no relative part (rtol=0), as check_if_same_as("
                 "within=) uses np.allclose(rtol=0); an empty number is no.",),
        also="is_equal_to= takes one number, or other numbers one for each. " + SAID,
    ),
    Entry(
        word="nums.replace_each_number_that", option="with_value= (one for each)",
        ours="""
            numbers = sdata.number_list([1, 5, 2, 8])
            numbers.replace_each_number_that(is_below=[3, 3, 4, 4], with_value=[3, 3, 4, 4])
        """,
        code={"NumPy": """
            import numpy as np
            # replace_each_number_that(is_below=other, with_value=other): the bigger of each pair
            np.maximum([1, 5, 2, 8], [3, 3, 4, 4])
        """},
        compare="value", tolerance=0.0,
        also="is_above=, is_below=, is_equal_to= ... and with_value= take one number, or other numbers one for each, "
             "compared and taken place by place (NumPy np.where(values < other, other, values)). " + SAID,
    ),
    Entry(
        word="nums.check_if_all_numbers", option="is_=",
        ours="""
            numbers = sdata.number_list([18.0, 21.5, float("inf"), 25.0])
            numbers.check_if_all_numbers(is_="finite")
        """,
        code={"NumPy": """
            import numpy as np
            values = np.array([18.0, 21.5, np.inf, 25.0])
            # check_if_all_numbers(is_="finite")
            bool(np.isfinite(values).all())   # (1)
        """},
        compare="value", tolerance=0.0,
        choices=("with is_= every number is tested, the empty ones too (an empty number is not finite), as "
                 "np.asarray_chkfinite checks.",),
        also="is_= takes the values of turn_into_yes_or_no(is_=); check_if_any_number(is_=) is np.any. " + SAID,
    ),
    Entry(
        word="block.change_shape_to", option="fill=",
        ours="""
            block = sdata.number_block([[1, 2, 3], [4, 5, 6]])
            block.change_shape_to(4, 2, fill=0)
        """,
        code={"NumPy": """
            import numpy as np
            a = np.array([[1, 2, 3], [4, 5, 6]])
            # change_shape_to(4, 2, fill=0)
            a.resize((4, 2), refcheck=False)
            a
        """},
        compare="value", tolerance=0.0,
        also='fill="repeat" repeats the numbers instead (NumPy np.resize); a number fills with that number after the '
             "numbers run out (np.pad of the flat numbers, then reshape). " + SAID,
    ),
    Entry(
        word="nums.count_in_bins", option="together_with=",
        ours="""
            numbers = sdata.number_list([1.0, 2.5, 3.1, 4.8, 2.2, 3.9])
            numbers.count_in_bins(edges=2, together_with=[[10, 12, 15, 11, 13, 14], [0, 1, 0, 1, 1, 0]],
                                  other_edges=[3, 2])
        """,
        code={"NumPy": """
            import numpy as np
            x = np.array([1.0, 2.5, 3.1, 4.8, 2.2, 3.9])
            # count_in_bins(edges=2, together_with=[second, third], other_edges=[3, 2])
            counts, edges = np.histogramdd(np.column_stack([x, [10, 12, 15, 11, 13, 14], [0, 1, 0, 1, 1, 0]]),
                                           bins=[2, 3, 2])
            counts
        """},
        compare="value", tolerance=0.0,
        also="One other list counts the pairs in a grid of bins (NumPy histogram2d); several give a block, one "
             "direction for each list. A set with an empty value is left out and counted in the sentence.",
    ),
    # ---------------------------------------------------------------- B3: NumPy's own files, and tensors
    Entry(
        word="nums.save", option='".npy"',
        ours="""
            import os, tempfile
            path = os.path.join(tempfile.mkdtemp(), "readings.npy")
            sdata.number_list([3.5, 5, None, 8]).save(path)
            sdata.number_list(path)
        """,
        code={"NumPy": """
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "readings.npy")
            # .save("readings.npy"), then read it back with number_list
            np.save(path, np.array([3.5, 5, np.nan, 8]))
            np.load(path, allow_pickle=False)   # (1)
        """},
        compare="value", tolerance=0.0,
        choices=("allow_pickle=False: a file that holds Python objects is refused, because reading it could run code.",),
        also="A .npy file of a grid read with sdata.number_list stops and names sdata.number_grid (never flattened). "
             + SAID,
    ),
    Entry(
        word="block.save", option='".npz"',
        ours="""
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "plate.npz")
            sdata.number_block(np.arange(24.0).reshape(2, 3, 4)).save(path)
            sdata.number_block(path, values="values")
        """,
        code={"NumPy": """
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "plate.npz")
            # .save("plate.npz"), then read it back with number_block("plate.npz", values="values")
            np.savez_compressed(path, values=np.arange(24.0).reshape(2, 3, 4))   # (1)
            np.load(path, allow_pickle=False)["values"]
        """},
        compare="value", tolerance=0.0,
        choices=("compressed (np.savez_compressed, J6): the same arrays as np.savez, smaller; np.load reads both. The "
                 "array is named as in the file the block came from, or \"values\".",),
        also="values= names the array of a .npz file that holds several, as for a MATLAB file; " + SAID,
    ),
    Entry(
        word="sdata.number_block", option="keep_on_disk= (a .npy file)",
        ours="""
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "big.npy")
            np.save(path, np.arange(12.0).reshape(3, 4))
            block = sdata.number_block(path, keep_on_disk=True)
            block.find_total()
        """,
        code={"NumPy": """
            import os, tempfile
            import numpy as np
            path = os.path.join(tempfile.mkdtemp(), "big.npy")
            np.save(path, np.arange(12.0).reshape(3, 4))
            # number_block("big.npy", keep_on_disk=True): a memory map, read when a word needs it
            mapped = np.load(path, mmap_mode="r")   # (1)
            float(np.nansum(mapped))
        """},
        compare="value", tolerance=0.0,
        choices=("the file is mapped read-only (mmap_mode=\"r\"), and copied once a word needs the numbers, so the "
                 "file itself is never written.",),
        also="Its shape and names are known at once, as for a netCDF file kept on disk. " + SAID,
    ),
    Entry(
        word="sdata.number_block", option="a DLPack tensor",
        ours="""
            import numpy as np
            class Tensor:   # stands in for a PyTorch, JAX or CuPy tensor in the computer's memory
                def __init__(self, a): self.a = a
                def __dlpack__(self, **how): return self.a.__dlpack__(**how)
                def __dlpack_device__(self): return self.a.__dlpack_device__()
            sdata.number_block(Tensor(np.arange(6.0).reshape(2, 3)))
        """,
        code={"NumPy": """
            import numpy as np
            class Tensor:
                def __init__(self, a): self.a = a
                def __dlpack__(self, **how): return self.a.__dlpack__(**how)
                def __dlpack_device__(self): return self.a.__dlpack_device__()
            # number_block(tensor): DLPack, then a copy, so the tensor never changes
            np.from_dlpack(Tensor(np.arange(6.0).reshape(2, 3))).copy()
        """},
        compare="value", tolerance=0.0,
        also="A tensor on a graphics card stops with the line that moves it to the computer's memory first "
             "(tensor.cpu()). " + SAID,
    ),

    # ---------------------------------------------------------------- B4: multiply and total over named directions
    Entry(
        word="block.find_dot_product_with",
        ours="""
            import numpy as np
            block = sdata.number_block(np.arange(24.0).reshape(2, 3, 4), directions_named=["time", "depth", "cell"])
            weights = sdata.number_block([[1.0, 2.0, 3.0, 4.0], [0.5, 0.5, 0.5, 0.5], [2.0, 1.0, 0.0, 1.0]],
                                         directions_named=["depth", "cell"])
            block.find_dot_product_with(weights, over=["depth", "cell"])
        """,
        code={"NumPy": """
            import numpy as np
            a = np.arange(24.0).reshape(2, 3, 4)
            w = np.array([[1.0, 2.0, 3.0, 4.0], [0.5, 0.5, 0.5, 0.5], [2.0, 1.0, 0.0, 1.0]])
            # find_dot_product_with(weights, over=["depth", "cell"])
            np.einsum("abc,bc->a", a, w)   # (1)   the same as np.tensordot(a, w, axes=2)
        """},
        compare="value", tolerance=1e-12,
        choices=("the directions are matched by name, one letter each in einsum; without over=, every direction both "
                 "blocks have is totalled (np.tensordot over all of them).",),
        also="A direction both have that over= leaves out is multiplied place by place and kept; directions that do "
             "not line up stop with block.show_how_it_lines_up_with(other) as the advice. " + SAID,
    ),

    # ---------------------------------------------------------------- B5: your own summary along directions
    Entry(
        word="nums.find_summary", option="by_running=",
        ours="""
            def spread(x):
                return x.max() - x.min()
            numbers = sdata.number_list([12, 15, 9, 20, 14])
            numbers.find_summary(by_running=spread)
        """,
        code={"NumPy": """
            import numpy as np
            def spread(x):
                return x.max() - x.min()
            # find_summary(by_running=spread): the function on the numbers as a NumPy array
            spread(np.array([12, 15, 9, 20, 14], dtype=float))
        """},
        compare="value", tolerance=1e-12,
        also="The function must give back one number; show= (the usual measures) and by_running= go one at a time. "
             + SAID,
    ),
    Entry(
        word="grid.find_summary", option="by_running=",
        ours="""
            def spread(x):
                return x.max() - x.min()
            grid = sdata.number_grid([[3, 9, 4], [10, 2, 7]])
            grid.find_summary(by_running=spread, in_each="row")
        """,
        code={"NumPy": """
            import numpy as np
            def spread(x):
                return x.max() - x.min()
            # find_summary(by_running=spread, in_each="row")
            np.apply_along_axis(spread, 1, np.array([[3, 9, 4], [10, 2, 7]], dtype=float))
        """},
        compare="value", tolerance=1e-12,
        also="in_each= keeps a row or a column for each answer, as grid.find_average(in_each=). " + SAID,
    ),
    Entry(
        word="block.find_summary", option="by_running=",
        ours="""
            import numpy as np
            def spread(x):
                return x.max() - x.min()
            block = sdata.number_block(np.arange(24.0).reshape(2, 3, 4) ** 1.5, directions_named=["hour", "row", "column"])
            block.find_summary(by_running=spread, over="hour")
        """,
        code={"NumPy": """
            import numpy as np
            def spread(x):
                return x.max() - x.min()
            a = np.arange(24.0).reshape(2, 3, 4) ** 1.5
            # find_summary(by_running=spread, over="hour")
            np.apply_along_axis(spread, 0, a)   # (1)
        """},
        compare="value", tolerance=1e-12,
        choices=("one number for each line; a function that gives several numbers or text stops with the advice to "
                 "use np.apply_along_axis on block.as_numpy() (J3). Empty numbers go to the function as they are.",),
        also="Numbers take it alone (one number), grids with in_each= or over=, blocks with over= or in_each=; over "
             "several directions they are joined first (np.moveaxis, reshape), as np.apply_over_axes is used. " + SAID,
    ),

    # ---------------------------------------------------------------- B6: kinds of numbers
    Entry(
        word="nums.find_kind_of_numbers",
        ours="""
            numbers = sdata.number_list([3, 5, 2, 8])
            numbers.find_kind_of_numbers()
        """,
        code={"NumPy": """
            import numpy as np
            # find_kind_of_numbers()
            kind = np.array([3, 5, 2, 8]).dtype.kind   # NumPy dtype
            {"b": "yes or no", "i": "whole numbers", "u": "whole numbers", "f": "decimal numbers"}[kind]
        """},
        compare="value", tolerance=0.0,
        also="It says NumPy's own name for the kind too (int64, float64, bool). " + SAID,
    ),
    Entry(
        word="nums.find_kind_of_numbers", option='show="biggest and smallest"',
        ours="""
            numbers = sdata.number_list([2.5, 3.0])
            numbers.find_kind_of_numbers(show="biggest and smallest")
        """,
        code={"NumPy": """
            import numpy as np
            import pandas as pd
            # find_kind_of_numbers(show="biggest and smallest")
            info = np.finfo(np.array([2.5, 3.0]).dtype)   # np.iinfo for whole numbers
            pd.DataFrame({"kind_of_numbers": ["decimal numbers"], "smallest": [float(info.min)], "biggest": [float(info.max)],
                          "step_at_one": [float(info.eps)], "digits_it_keeps": [int(info.precision)]})
        """},
        compare="table", tolerance=0.0,
        also="step_at_one is finfo eps (the step from 1 to the next decimal number) and digits_it_keeps is finfo "
             "precision; whole numbers leave both empty, as np.iinfo has neither. " + SAID,
    ),
    Entry(
        word="nums.turn_into_whole_numbers",
        ours="""
            numbers = sdata.number_list([2.0, 3.0, 7.0])
            numbers.turn_into_whole_numbers()
        """,
        code={"NumPy": """
            import numpy as np
            # turn_into_whole_numbers()
            np.array([2.0, 3.0, 7.0]).astype(np.int64)   # (1)
        """},
        compare="value", tolerance=0.0,
        choices=("a part after the point stops with the rounding words (round_to, round_down, round_up, "
                 "take_whole_part): NumPy astype would cut it off without a word; empty numbers stop too.",),
        also="Yes and no become 1 and 0; undo() brings the decimal numbers back. " + SAID,
    ),
    Entry(
        word="nums.turn_into_decimal_numbers",
        ours="""
            numbers = sdata.number_list([3, 5, 2])
            numbers.turn_into_decimal_numbers()
        """,
        code={"NumPy": """
            import numpy as np
            # turn_into_decimal_numbers()
            np.array([3, 5, 2]).astype(np.float64)
        """},
        compare="value", tolerance=0.0,
        also="Decimal numbers can also be empty; undo() brings the whole numbers back. " + SAID,
    ),
    # ---------------------------------------------------------------- B7: memory used
    Entry(
        word="nums.find_memory_used",
        ours="""
            grid = sdata.number_grid(rows=300, columns=400, filled_with=0)
            grid.find_memory_used()
        """,
        code={"NumPy": """
            import numpy as np
            # find_memory_used()
            np.zeros((300, 400)).nbytes
        """},
        compare="value", tolerance=0.0,
        also="It says the bytes for each number (itemsize) and kB or MB; a block kept on its file is not read. "
             + SAID,
    ),
    Entry(
        word="table.find_memory_used", data="marks",
        ours="""
            table = sdata.get_example("marks")
            table.find_memory_used()
        """,
        compare="none",
        note="Each library counts the memory its own way, and the sentence says which counted: a pandas table gives "
             "pandas df.memory_usage(deep=True).sum() (the text in the cells and the row labels too), a Polars table "
             "Polars df.estimated_size(). The two counts differ by design, so one library answer cannot stand for "
             "both engines here; the reliability study compares each with its own library on real data.",
    ),

    # ---------------------------------------------------------------- B8: whole numbers written in another base
    Entry(
        word="nums.find_number_fact", option='name="written in base"',
        ours="""
            numbers = sdata.number_list([5, -5, 255, 0])
            numbers.find_number_fact("written in base", base=2)
        """,
        code={"NumPy": """
            import numpy as np
            import pandas as pd
            values = [5, -5, 255, 0]
            # find_number_fact("written in base", base=2)
            pd.DataFrame({"number": [float(v) for v in values], "answer": [np.base_repr(v, 2) for v in values]})
        """},
        compare="table", tolerance=0.0,
        also="base= goes from 2 to 36; base=2 is np.binary_repr without width= (a fixed width in two's complement is "
             "left to NumPy). Decimals stop: whole numbers only, as work_on_bits. " + SAID,
    ),
]
