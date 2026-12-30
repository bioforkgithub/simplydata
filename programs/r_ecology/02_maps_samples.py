"""Understanding 103 Packages, chapter 19: simplydata and R: Ecology, communities and resistomes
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


# ---- Step 1: Read the practice table and turn the counts into shares
# This reads the practice table resistome: made-up counts of 14 resistance genes in samples from four sites:
# hospital effluent, a treatment plant, a harbour and fjord sediment. The samples got very different numbers
# of reads, so in a copy each count becomes its share of its own sample. Otherwise samples would look
# different only because they were read more or less.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("resistome")
genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", "aadA", "mphA",
         "vanA", "mcr1"]
shares = table.make_copy()
shares.add_row_summary_column("total", columns=genes, show="total")
for gene in genes:
    shares.change_column(gene, f"{gene} / total")

# ---- Step 2: A map of the samples
# Principal coordinates place the samples on a map so that samples with alike genes are close. The two new
# columns, PCo1 and PCo2, are the map: each dot is a sample, coloured by its site.
# R (vegan) job: principal coordinates analysis (wcmdscale).
shares.add_principal_coordinates(columns=genes)
chart = sdata.chart(shares)
chart.draw_dots(x="PCo1", y="PCo2", colour="site")
chart.save("map_of_samples.png")

# ---- Step 3: A map that keeps the order of distances
# NMDS tries many maps and keeps the one where the order of the distances is best kept. The stress says how
# well: here 0.16, so do not read much into small details.
# R (vegan) job: non-metric multidimensional scaling (metaMDS).
shares.add_nmds(columns=genes, measure="bray-curtis")
chart = sdata.chart(shares)
chart.draw_dots(x="NMDS1", y="NMDS2", colour="site")
chart.save("nmds_map.png")

# ---- Step 4: Correspondence axes
# Correspondence analysis makes a map from the profile of each sample, the share of each gene in it. This adds
# its first two axes as columns.
# R (vegan) job: correspondence analysis (cca).
shares.add_correspondence_axes(columns=genes)

# ---- Step 5: Let the data choose the number of clusters
# how_many="automatic" tries several numbers of clusters and keeps the best by the silhouette. The best is 3
# here, but its silhouette is only 0.26: the clusters are weak.
# R (vegan, cluster) job: hierarchical clusters and the silhouette (hclust, silhouette).
shares.add_clusters(columns=genes, how_many="automatic", test_method="hierarchical", measure="bray-curtis",
                    name="cluster_auto")

# ---- Step 6: Clusters by an ecology distance
# measure="bray-curtis" uses the distance ecologists use for counts and shares, here with four clusters, as
# many as there are sites. The count shows that the clusters are not the same as the sites.
# R (vegan) job: Bray-Curtis distances for clustering (vegdist).
shares.add_clusters(columns=genes, how_many=4, test_method="hierarchical", measure="bray-curtis")
counts = shares.count_each("cluster", for_each_group_in="site")
counts.show()

# ---- Step 7: Axes that separate the sites
# Linear discriminant analysis finds the mixes of temperature, salinity and reads that best tell the sites
# apart. The reads are how much of each sample was read, so part of the answer can come from the laboratory
# and not from the site.
# R (MASS) job: linear discriminant analysis (lda).
table.add_axes_that_separate_groups(columns=["temperature", "salinity", "reads"], for_each_group_in="site")


# ---- What you learned
# You can turn counts into shares, map samples with principal coordinates, NMDS and correspondence analysis,
# find clusters with an ecology distance, and find the axes that separate groups.
