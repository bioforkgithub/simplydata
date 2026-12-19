"""Understanding 101 Packages, chapter 19: simplydata and R: Ecology, communities and resistomes
Program 3 of 3: Do the groups differ in make-up?

What these R packages are for: These R packages look at many species or many genes at once: how diverse a
sample is, how samples differ in make-up, maps of samples, and log ratios for counts that are parts of a
whole.

What this program does: It tests whether the sites differ in their genes, finds the genes that make the
difference, and relates the make-up to the water.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_ecology/03_groups_differ_make_up.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table and name the gene columns
# This reads the practice table resistome: made-up counts of 14 resistance genes in water samples from three
# sites. The list genes names the count columns.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("resistome")
genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", "aadA", "mphA",
         "vanA", "mcr1"]

# ---- Step 2: Do the sites differ in their genes
# PERMANOVA tests whether the gene make-up differs between the sites, by shuffling the samples.
# R (vegan) job: PERMANOVA (adonis2).
table.compare_profiles_of(genes, for_each_group_in="site")

# ---- Step 3: The same question with ANOSIM
# ANOSIM compares the ranks of the distances within and between sites.
# R (vegan) job: analysis of similarities (anosim).
table.compare_profiles_of(genes, for_each_group_in="site", test_method="anosim")

# ---- Step 4: Which genes make the difference
# show="contributions" lists how much each gene adds to the difference between the sites.
# R (vegan) job: similarity percentages (simper).
table.compare_profiles_of(genes, for_each_group_in="site", show="contributions")

# ---- Step 5: PERMANOVA on log ratios
# measure="aitchison" compares the sites on the log ratios, which suits counts that are parts of a whole.
# R (vegan, zCompositions) job: PERMANOVA with the Aitchison distance (adonis2, cmultRepl).
table.compare_profiles_of(genes, for_each_group_in="site", measure="aitchison")

# ---- Step 6: Explain the make-up by the water
# Redundancy analysis asks how much of the gene make-up temperature and salinity explain.
# R (vegan) job: redundancy analysis (rda).
table.explain_profiles_of(genes, using=["temperature", "salinity"])

# ---- Step 7: Do two sets of columns go together
# The Mantel test asks whether samples far apart in genes are also far apart in temperature and salinity.
# R (vegan) job: the Mantel test (mantel).
table.find_correlation_between_profiles(first=genes, second=["temperature", "salinity"])


# ---- What you learned
# You can compare the make-up of groups with PERMANOVA and ANOSIM, find the genes behind a difference, use log
# ratios, explain the make-up by other columns, and run a Mantel test.
