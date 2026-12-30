"""Understanding 103 Packages, chapter 8: simplydata and SciPy
Program 11 of 21: Distances between rows, and clusters

What SciPy is for: SciPy is a toolbox for science. It has the statistical tests, the named distributions (like
the normal curve), ways to fit lines and curves, to solve equations, to find areas, to filter signals and to
work with grids as matrices or as pictures.

What this program does: It finds how different the rows are from each other, sorts them into groups and draws
the cluster tree.

Read it from the first line to the last. Each step says in plain words what it does and which SciPy job it is.
You do not need to know SciPy to read it. Run it with: python
programs/scipy/11_distances_between_rows_clusters.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table
# This reads the practice table meadow: 30 made-up plots in three fields, with the count of 10 kinds of plants
# in each plot.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("meadow")
table.show_first_rows(3)

# ---- Step 2: How different each plot is from each other plot
# columns= lists the plants to compare the plots on. The Bray-Curtis distance is 0 for plots with the same
# count of every plant and 1 for plots with no plant in common.
# SciPy job: distances between rows (pdist).
plants = ["clover", "daisy", "buttercup", "dandelion", "nettle", "thistle", "moss", "fern", "orchid", "yarrow"]
distances = table.find_distances_between_rows(columns=plants, names="plot")
distances.show_first_rows(3)

# ---- Step 3: Distances to the rows of another table
# This keeps two plots in a second table and finds how far every plot is from each of them.
# SciPy job: distances between the rows of two tables (cdist).
two_plots = table.make_copy()
two_plots.keep_rows_where("plot", is_one_of=["NG1", "NG2"])
to_two = table.find_distances_to_rows_of(two_plots, using=plants, test_method="bray-curtis", names="plot")
to_two.show_first_rows(5)

# ---- Step 4: Sort the plots into groups
# add_clusters() puts plots with similar plants in the same group, in a new column called cluster;
# test_method="hierarchical" joins the closest plots step by step. It always makes the groups you ask for. The
# silhouette says whether they are real, and here, at 0.18, they are not clear groups.
# SciPy job: hierarchical clustering (linkage, fcluster).
table.add_clusters(columns=plants, how_many=3, test_method="hierarchical")
table.count_each("cluster")

# ---- Step 5: Draw the cluster tree
# The tree shows which plots join first and at what distance. Plots that join low down are much alike. This
# tree uses the Bray-Curtis distance, so its groups can differ from those of the last step.
# SciPy job: hierarchical clustering and its tree (linkage, dendrogram).
chart = sdata.chart(table)
chart.draw_cluster_tree(columns=plants, measure="bray-curtis", names="plot")
chart.save("meadow_tree.png")


# ---- What you learned
# You can find the distances between rows and to the rows of another table, sort rows into clusters, and draw
# the cluster tree.
