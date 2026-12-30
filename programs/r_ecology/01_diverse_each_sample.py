"""Understanding 103 Packages, chapter 19: simplydata and R: Ecology, communities and resistomes
Program 1 of 3: How diverse is each sample?

What these R packages are for: These R packages look at many species or many genes at once: how diverse a
sample is, how samples differ in make-up, maps of samples, and log ratios for counts that are parts of a
whole.

What this program does: It finds how diverse each sample is, draws richness curves, makes log ratios and finds
distances between samples.

Read it from the first line to the last. Each step says in plain words what it does and which R job it is. You
do not need to know R to read it. Run it with: python programs/r_ecology/01_diverse_each_sample.py
"""
import simplydata as sdata


# ---- Step 1: Read the practice table and name the gene columns
# This reads the practice table resistome: made-up counts of 14 resistance genes in samples from four sites:
# hospital effluent, a treatment plant, a harbour and fjord sediment. The list genes names the count columns,
# so the next steps can use it.
# pandas job: reading a table from a file (here, a file that comes with simplydata).
table = sdata.get_example("resistome")
genes = ["blaTEM", "blaCTXM", "blaOXA48", "blaNDM", "sul1", "sul2", "tetA", "tetM", "qnrS", "ermB", "aadA", "mphA",
         "vanA", "mcr1"]

# ---- Step 2: How diverse is each sample
# This adds three columns: how many genes were found (richness), and two diversity numbers that also look at
# how even the counts are.
# R (vegan) job: richness and the Shannon and Simpson diversity (specnumber, diversity).
table.add_diversity_columns(columns=genes)
table.show_first_rows(3)

# ---- Step 3: Richness curves
# Each line shows how many genes you would find in fewer reads. A line that is still rising means more genes
# are left to find.
# R (vegan) job: rarefaction curves (rarecurve).
chart = sdata.chart(table)
chart.draw_richness_curves(columns=genes)
chart.save("richness_curves.png")

# ---- Step 4: Log ratios for counts that are parts of a whole
# Gene counts depend on how many reads a sample got. The centred log ratio compares each gene with the others
# in its sample; zeros are replaced first.
# R (zCompositions, compositions) job: zero replacement and centred log ratios (cmultRepl, clr).
table.add_log_ratio_columns(columns=genes)
table.show_first_rows(3)

# ---- Step 5: Distances between samples
# The Aitchison distance is the distance between the log ratios of two samples.
# R (vegan, zCompositions) job: the Aitchison distance (vegdist with method="aitchison").
table.find_distances_between_rows(columns=genes, measure="aitchison")


# ---- What you learned
# You can add richness and diversity, draw richness curves, turn counts into log ratios, and find the
# Aitchison distance between samples.
