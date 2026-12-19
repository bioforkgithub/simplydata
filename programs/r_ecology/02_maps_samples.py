"""Understanding 101 Packages, chapter 19: simplydata and R: Ecology, communities and resistomes
Program 2 of 3: Maps of samples

What these R packages are for: These R packages look at many species or many genes at once: how diverse a
sample is, how samples differ in make-up, maps of samples, and log ratios for counts that are parts of a
whole.

What this program does: It makes maps of the samples in several ways, finds clusters and finds the axes that
separate the sites.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_ecology/02_maps_samples.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table and name the gene columns
# This reads the practice table resistome: made-up counts of 14 resistance genes in water samples from three
# sites. The list genes names the count columns.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("resistome")
genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", "aadA", "mphA",
         "vanA", "mcr1"]

# ---- Step 2: A map of the samples
# Principal coordinates place the samples on a map so that samples with alike genes are close.
# R (vegan) job: principal coordinates analysis (wcmdscale).
table.add_principal_coordinates(columns=genes)
table.show_first_rows(3)

# ---- Step 3: A map that keeps the order of distances
# NMDS tries many maps and keeps the one where the order of the distances is best kept.
# R (vegan) job: non-metric multidimensional scaling (metaMDS).
table.add_nmds(columns=genes, measure="bray-curtis")

# ---- Step 4: Correspondence axes
# Correspondence analysis places samples and genes on the same map.
# R (vegan) job: correspondence analysis (cca).
table.add_correspondence_axes(columns=genes)

# ---- Step 5: Let the data choose the number of clusters
# how_many="automatic" tries several numbers of clusters and keeps the best by the silhouette.
# R (vegan, cluster) job: hierarchical clusters and the silhouette (hclust, silhouette).
table.add_clusters(columns=genes, how_many="automatic", test_method="hierarchical", measure="bray-curtis",
                   name="cluster_auto")

# ---- Step 6: Clusters by an ecology distance
# measure="bray-curtis" uses the distance ecologists use for counts, here with three clusters.
# R (vegan) job: Bray-Curtis distances for clustering (vegdist).
table.add_clusters(columns=genes, how_many=3, test_method="hierarchical", measure="bray-curtis")
table.count_each("cluster")

# ---- Step 7: Axes that separate the sites
# Linear discriminant analysis finds the mixes of temperature, salinity and reads that best tell the sites
# apart.
# R (MASS) job: linear discriminant analysis (lda).
table.add_axes_that_separate_groups(columns=["temperature", "salinity", "reads"], for_each_group_in="site")


# ---- What you learned
# You can map samples with principal coordinates, NMDS and correspondence analysis, find clusters with an
# ecology distance, and find the axes that separate groups.
