# The Bayesian models' R packages on Linux CI, from ONE dated build of Posit's public package manager.
#
# Why: Stan's draws for a given seed are only the same when the compiled model is the same (Stan reference manual,
# "Reproducibility": the Stan version, the included libraries, the C++ compiler and its flags must all be identical).
# rstanarm's models are compiled when the binary package is built. Posit builds rstanarm 2.32.2 again whenever the
# packages it is compiled against change (builds of 2026-12-05, 2026-12-12 and 2026-12-18 seen, all "2.32.2"), and
# the CI R library is installed again from "latest" every week. So with the same seed, the build of 2026-12-12 gave
# hours 2.31 to 3.35 and the build of 2026-12-18 gave 2.30 to 3.33, on every processor tried (AMD EPYC 7763, 9V45,
# 9V74, Intel Xeon 8573C, 6975P-C; Azure and AWS). The processor did not change the draws; the build did.
#
# So the Linux jobs (the tests that compare written outputs, and the docs rebuild that writes them) install these
# packages from the snapshot below, as ready-made binaries: nothing is compiled on the runner. The numbers still come
# from rstanarm and Stan; only the build is fixed. To move to newer builds, change SNAPSHOT, then rebuild the
# generated files on GitHub and commit them with the new numbers.
SNAPSHOT <- "2026-12-19"
PINNED <- c("rstanarm", "rstan", "StanHeaders", "RcppParallel", "posterior")

codename <- Sys.getenv("CODENAME")  # the Ubuntu release (/etc/os-release VERSION_CODENAME), e.g. "resolute"
if (!nzchar(codename)) stop("CODENAME is not set: give the Ubuntu release name")
repo <- paste0("https://packagemanager.posit.co/cran/__linux__/", codename, "/", SNAPSHOT)
mark <- file.path(.libPaths()[1], ".bayesian-snapshot")
done <- file.exists(mark) && identical(readLines(mark, warn = FALSE), paste(repo, paste(PINNED, collapse = ",")))
if (!done) {
  cat("installing", PINNED, "from", repo, "\n")
  install.packages(PINNED, repos = c(CRAN = repo), lib = .libPaths()[1])
}

# Every pinned package must load and be a build of the snapshot day or before, else the step fails here
built <- vapply(PINNED, function(p) {
  library(p, character.only = TRUE)
  fields <- strsplit(utils::packageDescription(p)$Built, "; ")[[1]]
  substr(fields[3], 1, 10)
}, "")
for (p in PINNED) cat(p, as.character(utils::packageVersion(p)), "built", built[[p]], "\n")
late <- PINNED[as.Date(built) > as.Date(SNAPSHOT)]
if (length(late)) stop("not the build of ", SNAPSHOT, ": ", paste(late, collapse = ", "))
writeLines(paste(repo, paste(PINNED, collapse = ",")), mark)
