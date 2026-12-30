# Export the Fang et al. (2016) Sierra Leone line list from the R package
# 'outbreaks' 1.9.0 (object ebola_sierraleone_2014) to a plain CSV.
#
# Input : raw/fang2016_sierraleone_via_outbreaks/extract/data/ebola_sierraleone_2014.RData
#         (extracted byte-exact from the CRAN tarball by scripts/extract_archives.py)
# Output: data/fang2016_sierraleone_linelist.csv
#
# Values are written exactly as held in the package: no recoding, no spelling
# fixes (e.g. chiefdom "Freetowm" is kept), dates as ISO 8601, missing as empty.
#
# Usage (from the repository root):
#   Rscript scripts/export_fang2016.R

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 0) stop("takes no arguments; run from the repository root")

src <- "raw/fang2016_sierraleone_via_outbreaks/extract/data/ebola_sierraleone_2014.RData"
out <- "data/fang2016_sierraleone_linelist.csv"
if (!file.exists(src)) stop("missing ", src, "; run scripts/extract_archives.py first")

e <- new.env()
loaded <- load(src, envir = e)
stopifnot(identical(loaded, "ebola_sierraleone_2014"))
x <- e$ebola_sierraleone_2014

expected <- c("id", "age", "sex", "status", "date_of_onset", "date_of_sample",
              "district", "chiefdom")
stopifnot(identical(names(x), expected), nrow(x) == 11903L, !anyDuplicated(x$id))

x$date_of_onset  <- format(x$date_of_onset,  "%Y-%m-%d")
x$date_of_sample <- format(x$date_of_sample, "%Y-%m-%d")
for (v in c("sex", "status", "district", "chiefdom")) x[[v]] <- as.character(x[[v]])

dir.create(dirname(out), showWarnings = FALSE)
con <- file(out, open = "wb")  # "\n" line endings on every platform
write.csv(x, con, row.names = FALSE, na = "", fileEncoding = "UTF-8")
close(con)
cat(sprintf("wrote %s: %d rows, %d confirmed, %d suspected\n", out, nrow(x),
            sum(x$status == "confirmed"), sum(x$status == "suspected")))
