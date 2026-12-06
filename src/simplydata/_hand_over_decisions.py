"""Hand-over decisions (approved by Manish 2026-11-28, "Yes go ahead"): why each hand-over stays one.

The final audit of 5,719 names found 1,016 names whose help hands over to the parent library (as_numpy(),
as_pandas(), as_polars(), as_sympy()), and 129 more whose help names a word but leaves a part of the job to the
library. Each of them is one of:
- LEAVE: left to the library on purpose, with a one-line reason (easy already there, or not a data job);
- NETWORKS: sparse grids, sparse solvers and graph routines, which come with the networks phase;
- LATER: a rare tool, an honest hand-over until a word comes later;
- POINTERS: an existing word already does the job, so help points to it;
- the rest are gaps that get words (batches 29-32): their help is unchanged until their batch is built. Batch 29
  (SymPy's matrix steps and eight SymPy distributions) and batch 32 (SciPy's spread-out points, distances, linkages
  and MATLAB files; NumPy's holidays and text from the end) are built: those names now point to their words in
  _other_names.py and are no longer hand-overs.
decide() adds the reason to each help text; the tests check that every name below is still in its list.
"""

from __future__ import annotations

LEAVE_NOTE = "; left to the library on purpose: "
NETWORKS_NOTE = "; coming with the networks phase of simplydata"
LATER_NOTE = "; coming later in simplydata"

# (class, namespace list, reason, names)
DECISIONS = [
    ('LEAVE', 'numpy',
     'simplydata keeps whole numbers and decimals itself; round_to changes values',
     'astype'),
    ('LEAVE', 'numpy',
     'np.logical_xor(first, second) is one line of NumPy on yes or no values',
     'logical_xor'),
    ('LEAVE', 'numpy',
     'np.trim_zeros(numbers.as_numpy()) is one line',
     'trim_zeros'),
    ('LEAVE', 'scipy',
     "a warning of SciPy's filter design",
     'BadCoefficients'),
    ('LATER', 'scipy',
     '',
     'check_COLA closest_STFT_dual_window gauss_spline symiirorder1 symiirorder2 unique_roots geometric_slerp '
     'FortranFile readsav RigidTransform RotationSpline Slerp CZT ZoomFFT czt czt_points zoom_fft'),
    ('LEAVE', 'linalg',
     'building blocks for writing numerical algorithms (updating a QR, Frechet derivative, balancing), not a data '
     'job',
     'clarkson_woodruff_transform expm_cond expm_frechet matrix_balance qr_delete qr_insert qr_multiply qr_update'),
    ('LEAVE', 'sympy',
     "SymPy's polynomial machinery (domains, rings, orders, their errors): simplydata's polynomial words choose "
     'them',
     'AlgebraicField CC CoercionFailed ComplexField ComputationFailed Domain EPath EX EXRAW EvaluationFailed '
     'ExactQuotientFailed ExpressionDomain ExtraneousFactors FF FF_gmpy FF_python FiniteField FractionField GF '
     'GMPYFiniteField GMPYIntegerRing GMPYRationalField GeneratorsNeeded HeuristicGCDFailed HomomorphismFailed '
     'IntegerRing IsomorphismFailed Monomial NotAlgebraic NotInvertible NotReversible OperationNotSupported '
     'Options PolificationFailed PolynomialDivisionFailed PolynomialRing PythonFiniteField PythonIntegerRing QQ '
     'QQ_I QQ_gmpy QQ_python RR RationalField RealField RefinementFailed RootSum UnificationFailed ZZ ZZ_I '
     'ZZ_gmpy ZZ_python construct_domain epath field field_isomorphism grevlex grlex hypersimilar igrevlex igrlex '
     'ilex is_zero_dimensional lex parallel_poly_from_expr prime_decomp prime_valuation primitive_element '
     'ratsimpmodprime ring round_two sfield sqf_norm sring to_number_field vfield vring xfield xring'),
    ('LEAVE', 'sympy',
     "an internal of SymPy's lambdify",
     'DeferredVector'),
    ('LEAVE', 'sympy',
     'G11 (approved): tensors and indexed arrays stay in SymPy',
     'DenseNDimArray Idx ImmutableDenseNDimArray ImmutableSparseNDimArray Indexed IndexedBase '
     'MutableDenseNDimArray MutableSparseNDimArray NDimArray SparseNDimArray derive_by_array '
     'get_contraction_structure get_indices permutedims shape tensorcontraction tensordiagonal tensorproduct'),
    ('LATER', 'sympy',
     '',
     'DotProduct FunctionMatrix MatAdd MatMul MatPow MatrixExpr MatrixPermute MatrixSlice MatrixSymbol OneMatrix '
     'PermutationMatrix ZeroMatrix apply_finite_diff approximants block_collapse blockcut classify_ode '
     'classify_pde collect_const cycle_length euler_equations exp_polar finite_diff_weights homogeneous_order '
     'jordan_cell matrix_symbols ode_order pde_separate pde_separate_add pde_separate_mul periodic_argument '
     'piecewise_exclusive polar_lift polarify principal_branch randprime rot_givens singularityintegrate '
     'unbranched_argument unpolarify'),
    ('LEAVE', 'sympy',
     'tools for programming SymPy itself (tree walking, pattern variables, list helpers, development tools)',
     'Dummy PrecisionExhausted SYMPY_DEBUG Wild WildFunction arity bottom_up capture comp dict_merge doctest '
     'evaluate factor_nc filldedent group has_dups has_variety lazy_function memoize_property numbered_symbols '
     'postfixes prefixes public rotations sift threaded timed use xthreaded plot_backends'),
    ('LEAVE', 'sympy',
     'simplydata numbers and formulas are real numbers',
     'I'),
    ('LEAVE', 'sympy',
     'an exact grid has at most 12 rows and columns, so sparse storage brings nothing',
     'ImmutableSparseMatrix MutableSparseMatrix SparseMatrix'),
    ('LEAVE', 'sympy',
     'SymPy\'s old class; numbers.find_number_fact("carmichael") tests a number',
     'carmichael'),
    ('LEAVE', 'sympy',
     'grid.as_numpy() is the word that gives a grid to NumPy',
     'list2numpy matrix2numpy'),
    ('LEAVE', 'sympy',
     'sdata.solve(..., exactly=True) with rules gives where a formula is defined',
     'not_empty_in'),
    ('LEAVE', 'sympy',
     'they open a window; formula.show_as_latex() gives the LaTeX',
     'preview print_gtk'),
    ('NETWORKS', 'sympy',
     '',
     'topological_sort'),
    ('LEAVE', 'table',
     'pandas object settings (flags, attributes, sparse values, memory size): not a data job',
     'attrs flags set_flags sparse nbytes Flags'),
    ('LEAVE', 'groups',
     'G12 (approved): simplydata has no pipe; words chain one after the other',
     'pipe'),
    ('LEAVE', 'table',
     'hash values are not stable across Polars versions, so not safe as IDs; table.show_duplicate_rows() finds '
     'repeats',
     'hash_rows hash'),
    ('LEAVE', 'table',
     'memory layout, storage types and devices; simplydata chooses them itself, not a data job',
     'match_to_schema n_chunks rechunk chunk_lengths ext get_chunks reinterpret to_physical convert_dtypes '
     'infer_objects memory_usage estimated_size shrink_to_fit shrink_dtype'),
    ('LEAVE', 'table',
     'table.as_polars().to_arrow() is one call',
     'to_arrow'),
    ('LEAVE', 'table',
     'prints Polars code that rebuilds the object',
     'to_init_repr'),
    ('LEAVE', 'table',
     'G12 (approved): simplydata keeps one value in each cell (packing columns into one record column is Polars '
     'plumbing)',
     'to_struct'),
    ('LEAVE', 'table',
     'Polars engines, settings, catalogs, cloud credentials and extension types: how Polars runs, not a data job '
     '(simplydata makes no network connections)',
     'BaseExtension Catalog CompatLevel Config CredentialProvider CredentialProviderAWS CredentialProviderAzure '
     'CredentialProviderGCP Engine Extension FileProviderArgs GPUEngine InMemoryEngine Map '
     'ParquetDecryptionProperties ParquetEncryptionProperties QueryOptFlags RemoteEngine ScanCastOptions '
     'StreamingEngine StringCache Struct'),
    ('LEAVE', 'ndarray',
     'memory layout, storage types and devices; simplydata chooses them itself, not a data job',
     'base byteswap ctypes data device dtype flags getfield itemsize nbytes setfield setflags strides to_device '
     'view'),
    ('LEAVE', 'ndarray',
     'one NumPy call on numbers.as_numpy(); replace_numbers_where picks from two',
     'choose tolist'),
    ('LEAVE', 'random',
     'random-number engines and their states; with_seed= gives the same numbers again, not a data job',
     'BitGenerator MT19937 PCG64 PCG64DXSM Philox SFC64 get_bit_generator get_state set_bit_generator set_state '
     'bytes'),
    ('LEAVE', 'npma',
     'simplydata keeps an empty cell where NumPy masks a value, so masks, fill values and masked arrays are not '
     'needed',
     'MAError MaskError MaskType MaskedArray allequal anom anomalies append atleast_1d atleast_2d atleast_3d '
     'bool_ clump_masked clump_unmasked common_fill_value concatenate default_fill_value expand_dims '
     'flatnotmasked_contiguous flatnotmasked_edges flatten_mask flatten_structured_array fromflex getdata getmask '
     'getmaskarray harden_mask hsplit hstack ids in1d innerproduct isMA isMaskedArray is_mask isarray make_mask '
     'make_mask_descr make_mask_none mask_cols mask_or mask_rowcols mask_rows masked masked_all masked_all_like '
     'masked_print_option masked_singleton maximum_fill_value minimum_fill_value mr_ mvoid ndenumerate ndim '
     'nomask notmasked_contiguous notmasked_edges outerproduct repeat reshape resize round_ row_stack '
     'set_fill_value shape soften_mask squeeze swapaxes take vstack'),
    ('LEAVE', 'npstrings',
     'bytes and character codes: simplydata keeps text as text',
     'decode encode'),
    ('LEAVE', 'npstrings',
     'rare text steps on NumPy arrays (tabs, % formatting, ordering text); text in simplydata lives in table '
     'columns',
     'expandtabs greater greater_equal less less_equal mod translate'),
    ('NETWORKS', 'sparse',
     '',
     'SparseEfficiencyWarning SparseWarning bsr_array bsr_matrix coo_array coo_matrix csc_array csc_matrix '
     'csr_array csr_matrix dia_array dia_matrix dok_array dok_matrix expand_dims find get_index_dtype hstack '
     'issparse isspmatrix isspmatrix_bsr isspmatrix_coo isspmatrix_csc isspmatrix_csr isspmatrix_dia '
     'isspmatrix_dok isspmatrix_lil kron kronsum lil_array lil_matrix load_npz permute_dims rand random '
     'safely_cast_index_arrays save_npz sparray spmatrix swapaxes vstack ArpackError ArpackNoConvergence '
     'LaplacianNd LinearOperator MatrixRankWarning aslinearoperator expm funm_multiply_krylov inv matrix_power '
     'norm use_solver NegativeCycleError bellman_ford breadth_first_order breadth_first_tree connected_components '
     'construct_dist_matrix csgraph_from_dense csgraph_from_masked csgraph_masked_from_dense csgraph_to_dense '
     'csgraph_to_masked depth_first_order depth_first_tree dijkstra floyd_warshall johnson laplacian maximum_flow '
     'minimum_spanning_tree reconstruct_path reverse_cuthill_mckee shortest_path structural_rank yen bicg '
     'bicgstab cg cgs eigs eigsh gcrotmk gmres lgmres lobpcg lsmr lsqr minres qmr spsolve spsolve_triangular '
     'tfqmr'),
    ('LEAVE', 'hierarchy',
     "internal checks and conversions of SciPy's linkage format; the clusters and the tree are words already",
     'ClusterNode ClusterWarning correspond from_mlab_linkage is_isomorphic is_monotonic is_valid_im '
     'is_valid_linkage num_obs_linkage to_mlab_linkage to_tree'),
    ('NETWORKS', 'hierarchy',
     '',
     'DisjointSet'),
    ('LATER', 'hierarchy',
     '',
     'inconsistent leaves_list maxRstat maxdists maxinconsts'),
    ('LEAVE', 'scipy',
     'errors of the Fortran reader',
     'FortranEOFError FortranFormattingError'),
    ('NETWORKS', 'scipy',
     '',
     'hb_read hb_write mminfo mmread mmwrite'),
    ('LEAVE', 'scipy',
     'already plain in SciPy: scipy.constants.Avogadro is the number itself, and convert_temperature is one call',
     'Avogadro Boltzmann Btu Btu_IT Btu_th ConstantWarning G Julian_year N_A Planck R Rydberg Stefan_Boltzmann '
     'Wien acre angstrom arcmin arcminute arcsec arcsecond astronomical_unit atm atmosphere atomic_mass atto au '
     'bar barrel bbl blob c calorie calorie_IT calorie_th carat centi convert_temperature day deci degree '
     'degree_Fahrenheit deka dyn dyne e eV electron_mass electron_volt elementary_charge epsilon_0 erg exa exbi '
     'femto fermi fine_structure fluid_ounce fluid_ounce_US fluid_ounce_imp foot g gallon gallon_US gallon_imp '
     'gas_constant gibi giga golden_ratio grain gram gravitational_constant h hbar hectare hecto horsepower hour '
     'hp inch k kgf kibi kilo kilogram_force kmh knot lambda2nu lb lbf light_year liter litre long_ton m_e m_n '
     'm_p m_u mach mebi mega metric_ton micro micron mil mile milli minute mmHg mph mu_0 nano nautical_mile '
     'neutron_mass nu2lambda ounce oz parsec pebi peta physical_constants pi pico point pound pound_force '
     'precision proton_mass psi pt quecto quetta ronna ronto short_ton sigma slinch slug speed_of_light '
     'speed_of_sound stone survey_foot survey_mile tebi tera ton_TNT torr troy_ounce troy_pound u unit value week '
     'yard year yobi yocto yotta zebi zepto zero_Celsius zetta'),
    ('LEAVE', 'stats',
     "the base class and an internal step of SciPy's quasi-random engines",
     'QMCEngine update_discrepancy'),
    ('LEAVE', 'scipy',
     "SciPy's own helpers for its distance functions (wrappers, checks, Python's partial and Callable)",
     'CDistMetricWrapper Callable MetricInfo PDistMetricWrapper is_valid_dm is_valid_y num_obs_dm num_obs_y '
     'partial rel_entr'),
    ('LATER', 'matrix',
     '',
     'C D H as_real_imag dual get_diag_blocks hat jordan_block lll lll_transform project vec vech vee wilkinson'),
    ('LEAVE', 'matrix',
     "SymPy's own Matrix internals (storage, iteration, printing, the expression tree)",
     'as_immutable as_mutable atoms doit from_dok has is_Matrix is_MatrixExpr iter_items iter_values key2bounds '
     'key2ij kind one print_nonzero table to_DM todod todok zero'),
    ('NETWORKS', 'matrix',
     '',
     'connected_components connected_components_decomposition strongly_connected_components '
     'strongly_connected_components_decomposition'),
    ('LEAVE', 'matrix',
     "every word gives a new grid (no copy needed); grid.show() shows the cells and letters; the exact grid's "
     'as_sympy() then .n() gives decimals',
     'copy free_symbols n values'),
    ('LATER', 'sympystats',
     '',
     'Benini BernoulliProcess BetaNoncentral CentralMoment CircularEnsemble CircularOrthogonalEnsemble '
     'CircularSymplecticEnsemble CircularUnitaryEnsemble ContinuousDistributionHandmade ContinuousMarkovChain '
     'ContinuousRV Covariance CrossCovarianceMatrix Davis DiscreteDistributionHandmade DiscreteMarkovChain '
     'DiscreteRV DiscreteTimeStochasticProcess ExpectationMatrix FiniteDistributionHandmade FiniteRV FisherZ '
     'FlorySchulz GammaProcess GaussianEnsemble GaussianOrthogonalEnsemble GaussianSymplecticEnsemble '
     'GaussianUnitaryEnsemble GeneralizedMultivariateLogGamma GeneralizedMultivariateLogGammaOmega '
     'GeneratorMatrixOf H Hermite IdealSoliton JointEigenDistribution JointRV Kumaraswamy LogCauchy LogitNormal '
     'MatrixGamma Moment MultivariateEwens MultivariateLaplace NegativeMultinomial NormalGamma PoissonProcess '
     'QuadraticU Rademacher RobustSoliton ShiftedGompertz StochasticProcess StochasticStateSpaceOf '
     'TransitionMatrixOf VarianceMatrix WienerProcess characteristic_function cmoment correlation coskewness '
     'covariance dependent factorial_moment given independent joint_eigen_distribution level_spacing_distribution '
     'marginal_distribution moment moment_generating_function pspace random_symbols sample_stochastic_process '
     'sampling_density smoment where'),
    ('LEAVE', 'rolling',
     "an attribute of pandas' window object (the settings it was made with), not a step",
     'exclusions method ndim obj'),
    ('LEAVE', 'rolling',
     'G12 (approved): simplydata has no pipe; words chain one after the other',
     'pipe'),
    ('LEAVE', 'expanding',
     "an attribute of pandas' window object (the settings it was made with), not a step",
     'center closed exclusions method ndim obj on step win_type window'),
    ('LEAVE', 'expanding',
     'G12 (approved): simplydata has no pipe; words chain one after the other',
     'pipe'),
    ('LEAVE', 'ewm',
     "an attribute of pandas' window object (the settings it was made with), not a step",
     'center closed exclusions method ndim obj on online step win_type window'),
    ('LEAVE', 'resample',
     "an attribute of pandas' window object (the settings it was made with), not a step ('a' is the probe table's "
     'own column)',
     'a'),
    ('LEAVE', 'resample',
     "an attribute of pandas' window object (the settings it was made with), not a step",
     'ax binner groups indices ndim ngroups'),
    ('LEAVE', 'resample',
     'the rows of one period are table.keep_rows_where("date", is_between=[...])',
     'get_group'),
    ('LEAVE', 'resample',
     'G12 (approved): simplydata has no pipe; words chain one after the other',
     'pipe'),
    ('LEAVE', 'numpy',
     'np.binary_repr(5) writes the bits as text in one line',
     'base_repr binary_repr'),
    ('LEAVE', 'numpy',
     'storage types and units of dates and numbers: simplydata chooses them itself',
     'datetime64 datetime_as_string datetime_data int_ timedelta64'),
    ('LATER', 'numpy',
     '',
     'histogram2d histogramdd'),
    ('LEAVE', 'numpy',
     'simplydata numbers and formulas are real numbers',
     'iscomplexobj isrealobj real_if_close sort_complex'),
    ('LEAVE', 'numpy',
     'memory-mapped arrays: storage, not a data job',
     'memmap'),
    ('LEAVE', 'fft',
     'speed tuning: take_fourier_transform chooses the length',
     'next_fast_len prev_fast_len'),
    # NumPy gaps step 0 (2026-12-06, J1): the exact NumPy call, and why it stays one
    ('LEAVE', 'numpy',
     'reading raw text with a pattern is an expert job; sdata.number_list reads files of numbers',
     'fromregex'),
    ('LEAVE', 'numpy',
     'turning positions into one another is NumPy plumbing; find_positions_where gives the positions you need',
     'ravel_multi_index unravel_index'),
    ('LEAVE', 'fft',
     'Hermitian-signal plumbing; take_fourier_transform and find_inverse_fourier_transform cover the use',
     'hfft ihfft'),
    ('LEAVE', 'linalg',
     'linear algebra on blocks of more than two directions (expert); a grid has solve_for and take_inverse',
     'tensorsolve tensorinv'),
    ('LEAVE', 'table',
     'array shapes of one column: a simplydata table is named columns',
     'squeeze reshape'),
    ('LEAVE', 'table',
     'data-lake catalogs, servers and streams between programs need connections or credentials; simplydata makes '
     'no network connections',
     'to_iceberg write_delta write_iceberg write_ipc_stream'),
    ('LEAVE', 'table',
     'pickle files can run code when read, which is unsafe for sensitive data; simplydata reads and writes data '
     'files only',
     'to_pickle'),
    ('LEAVE', 'text',
     'bytes and character codes: simplydata keeps text as text',
     'decode encode len_bytes'),
    ('LEAVE', 'dates',
     'storage types and units of dates and numbers: simplydata chooses them itself',
     'as_unit freq to_pydatetime unit cast_time_unit'),
    ('LEAVE', 'sdata',
     'data-lake catalogs, servers and streams between programs need connections or credentials; simplydata makes '
     'no network connections',
     'read_iceberg read_database_uri read_delta read_ipc_schema read_ipc_stream'),
    ('LEAVE', 'sdata',
     'pickle files can run code when read, which is unsafe for sensitive data; simplydata reads and writes data '
     'files only',
     'read_pickle'),
    ('LEAVE', 'table',
     "Polars' own formats for its objects (serialised plans, a printed repr, torch tensors)",
     'deserialize serialize'),
    ('LEAVE', 'sdata',
     "Polars' own formats for its objects (serialised plans, a printed repr, torch tensors)",
     'from_repr from_torch'),
    ('LEAVE', 'sdata',
     'file internals: table.describe_columns() shows the columns once read',
     'read_parquet_metadata read_parquet_schema'),
]

# an existing word does the job: the whole help text
POINTERS = {
    ('numpy', 'polydiv'):
        'sdata.formula("x**3 - 2*x + 5"), then formula.divide_by("x - 1") divides one polynomial by another '
        '(SymPy div)',
    ('sympy', 'diagonalize_vector'):
        'sdata.number_grid([1, 2, 3], kind="diagonal") puts the numbers on the diagonal',
    ('sympy', 'symarray'):
        'sdata.number_grid([["a", "b"], ["c", "d"]], exactly=True) makes a grid of letters',
    ('matrix', 'companion'):
        'sdata.number_grid([1, -6, 11, -6], kind="companion")',
    ('matrix', 'fill'):
        'sdata.number_grid(rows=2, columns=3, filled_with=7) makes a grid of one number',
    ('matrix', 'replace'):
        'sdata.number_grid([["a", 1], [2, "a"]], exactly=True), then its find_value_at(a=3) puts a value in for a '
        'letter',
    ('matrix', 'xreplace'):
        'sdata.number_grid([["a", 1], [2, "a"]], exactly=True), then its find_value_at(a=3) puts a value in for a '
        'letter',
    ('table', 'set_axis'):
        'table.rename_columns(new_names=["first", "second", ...]) names every column at once, in order',
    ('table', 'fold'):
        'table.add_column("total", by_running=combine) runs your own function on each row, which is what a fold '
        'across the columns does',
    ('table', 'reduce'):
        'table.add_column("total", by_running=combine) runs your own function on each row, which is what a reduce '
        'across the columns does',
    ('table', 'to_pandas'):
        'table.as_pandas() gives the table as pandas (table.as_polars() gives it as Polars)',
}



def decide(spaces: dict) -> dict:
    """Add each decision to the help text of its names (spaces: {namespace: {name: text}}), and put the pointers in.
    A name that is no longer in its list raises KeyError, so a moved name cannot lose its reason unnoticed."""
    for cls, space, reason, names in DECISIONS:
        note = {"LEAVE": LEAVE_NOTE + reason, "NETWORKS": NETWORKS_NOTE, "LATER": LATER_NOTE}[cls]
        for name in names.split():
            spaces[space][name] = spaces[space][name] + note
    for (space, name), text in POINTERS.items():
        spaces[space][name]  # noqa: B018 - the name must already be in its list
        spaces[space][name] = text
    return spaces
