# Weekly Ebola cases by country, March 2014 to July 2015, drawn in the layout of
# CDC's MMWR figure (Bell et al., MMWR Suppl 2016;65(3):4-11, Figure 1:
# https://www.cdc.gov/mmwr/volumes/65/su/su6503a2.htm), from data in this
# repository.
#
# This is an APPROXIMATION of that figure, not a copy. CDC does not cite a data
# source for its curves and calls them "approximate". Here they are built from
# the WHO VHF database line list released by Garske et al. (2017), counted by
# week. See docs/INVENTORY.md and SOURCES.md for that line list's coverage and
# quirks, and the README section "CDC-style figure" for how it compares with CDC's.
#
# Input : raw/garske2017_linelist/rstb20160308_si_001.csv
# Output: <out>.png  the figure
#         <out>.csv  the weekly counts behind it, raw and as plotted
#
# Options (all optional; defaults shown):
#   --date=report       count by week of report (DateReport); rows without one are
#                       left out and counted in the caption. Or --date=onset, which
#                       uses DateOnsetInferred (missing for only 20 rows).
#   --cases=all         confirmed + probable + suspected (WHO's case count).
#                       Or --cases=cp for confirmed + probable only.
#   --smooth=spline     cubic smoothing spline (stats::smooth.spline, spar 0.5),
#                       floored at zero, like CDC's smooth curves. Or --smooth=mean3
#                       (3-week centred mean) or --smooth=none.
#   --out=figures/cdc_style_weekly_cases   (a relative path is taken from the
#                       repository root)
#   --root=<path>       the repository root; found from this script's location
#                       when not given
#
# Usage (from any folder, or source() it in RStudio):
#   Rscript scripts/figure_cdc_style.R
#   Rscript scripts/figure_cdc_style.R --cases=cp --out=figures/cdc_style_weekly_cases_cp
#
# Requires R >= 4.2 and ggplot2 >= 3.4 (tested with 3.4.4 and 4.0.3).

if (!requireNamespace("ggplot2", quietly = TRUE))
  stop("this script needs the ggplot2 package: install.packages(\"ggplot2\")")
if (packageVersion("ggplot2") < "3.4.0")
  stop("this script needs ggplot2 >= 3.4.0; found ", packageVersion("ggplot2"))
suppressPackageStartupMessages(library(ggplot2))

# ---- options ---------------------------------------------------------------
opts <- list(date = "report", cases = "all", smooth = "spline",
             out = "figures/cdc_style_weekly_cases", root = "")
allowed <- list(date = c("report", "onset"), cases = c("all", "cp"),
                smooth = c("spline", "mean3", "none"))
for (a in commandArgs(trailingOnly = TRUE)) {
  m <- regmatches(a, regexec("^--([a-z]+)=(.+)$", a))[[1]]
  if (length(m) != 3 || !m[2] %in% names(opts)) stop("unknown argument: ", a)
  if (m[2] %in% names(allowed) && !m[3] %in% allowed[[m[2]]])
    stop("--", m[2], " must be one of: ", paste(allowed[[m[2]]], collapse = ", "))
  opts[[m[2]]] <- m[3]
}

# ---- locate the repository -------------------------------------------------
# The repository root is the folder above scripts/. Found from source()'s ofile
# when sourced (checked first: a sourcing session's own --file= names a
# different script), else from Rscript's --file=, else the working directory.
this_script <- function() {
  for (i in rev(seq_len(sys.nframe()))) {
    f <- sys.frame(i)$ofile
    if (!is.null(f)) return(normalizePath(f))
  }
  f <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(f) == 1) normalizePath(f) else NA_character_
}
root <- if (nzchar(opts$root)) opts$root else {
  s <- this_script()
  if (!is.na(s) && basename(dirname(s)) == "scripts") dirname(dirname(s)) else getwd()
}
in_root <- function(p) if (grepl("^([A-Za-z]:)?[/\\\\]", p)) p else file.path(root, p)

src <- in_root("raw/garske2017_linelist/rstb20160308_si_001.csv")
if (!file.exists(src)) stop("missing ", src, "; pass --root=<repository root>")
out <- in_root(opts$out)

WINDOW <- as.Date(c("2014-03-01", "2015-07-31"))  # CDC figure's x range
COUNTRIES <- c("Guinea", "Liberia", "Sierra Leone")
SPAR <- 0.5

# ---- weekly counts ---------------------------------------------------------
g <- read.csv(src, stringsAsFactors = FALSE, na.strings = c("", "NA"))
stopifnot(nrow(g) == 33338L,
          all(c("Country", "EpiCaseDef", "DateReport", "DateOnsetInferred") %in% names(g)))
defs <- if (opts$cases == "all") c("confirmed", "probable", "suspected") else c("confirmed", "probable")
g <- g[g$EpiCaseDef %in% defs, ]
date_col <- if (opts$date == "report") "DateReport" else "DateOnsetInferred"
g$date <- as.Date(g[[date_col]])

excluded <- table(factor(g$Country[is.na(g$date)], levels = COUNTRIES))
g <- g[!is.na(g$date), ]
g$week <- g$date - (as.integer(format(g$date, "%u")) - 1L)  # Monday-start weeks

weeks <- seq(WINDOW[1] - (as.integer(format(WINDOW[1], "%u")) - 1L), WINDOW[2], by = "week")
counts <- do.call(rbind, lapply(COUNTRIES, function(cty) {
  n <- as.vector(table(factor(g$week[g$Country == cty], levels = as.character(weeks))))
  plotted <- switch(opts$smooth,
    none   = n,
    mean3  = as.vector(stats::filter(n, rep(1 / 3, 3), sides = 2)),
    spline = pmax(0, predict(smooth.spline(seq_along(n), n, spar = SPAR), seq_along(n))$y))
  if (opts$smooth == "mean3") {  # ends: mean of the available neighbours
    plotted[1] <- mean(n[1:2]); plotted[length(n)] <- mean(n[length(n) - 1:0])
  }
  data.frame(country = cty, week_start = weeks, cases = n, plotted = round(plotted, 2))
}))

# ---- figure ----------------------------------------------------------------
INK <- "#191919"; INK2 <- "#666666"; BLUE <- "#1f5aa6"
peaks <- do.call(rbind, lapply(split(counts, counts$country), function(d) d[which.max(d$plotted), ]))
ymax <- max(100, ceiling(max(counts$plotted) / 100) * 100)
# Direct labels: the highest point of each curve where no other curve passes
# within 8% of the axis height of the label over the 3 weeks either side (the
# label's width); the peak if there is none.
label_at <- function(cty) {
  d <- counts[counts$country == cty, ]
  for (i in order(-d$plotted)[seq_len(min(20, nrow(d)))]) {
    near <- abs(as.numeric(counts$week_start - d$week_start[i])) <= 21
    oth <- counts$plotted[counts$country != cty & near]
    if (all(abs(oth - (d$plotted[i] + 0.04 * ymax)) > 0.08 * ymax)) return(d[i, ])
  }
  d[which.max(d$plotted), ]
}
labels_df <- do.call(rbind, lapply(COUNTRIES, label_at))
fmt <- function(x) format(x, big.mark = ",")
date_lab <- if (opts$date == "report") "week of report" else "week of symptom onset"
case_lab <- if (opts$cases == "all") "confirmed, probable and suspected" else "confirmed and probable"
smooth_lab <- switch(opts$smooth, spline = sprintf("cubic smoothing spline (spar %.1f)", SPAR),
                     mean3 = "3-week centred mean", none = "not smoothed")
excl_lab <- if (sum(excluded) > 0)
  sprintf(" %s cases without a %s date are left out (Guinea %s, Liberia %s, Sierra Leone %s).",
          fmt(sum(excluded)), opts$date, fmt(excluded[["Guinea"]]),
          fmt(excluded[["Liberia"]]), fmt(excluded[["Sierra Leone"]])) else ""
caption <- paste0(
  paste(strwrap(paste0("Cases (", case_lab, ") by ", date_lab, " (weeks start Monday); ",
                       smooth_lab, ".", excl_lab), width = 150), collapse = "\n"), "\n",
  "Data: WHO VHF database line list released by Garske et al. 2017, Phil Trans R Soc B 372:20160308 ",
  "(CC BY 4.0), via WestAfrica_Ebola_2014-2016_data.\n",
  "Layout after CDC, MMWR Suppl 2016;65(3), Figure 1. An approximation from a different source: ",
  "these are not CDC's data.")

title <- if (opts$date == "report") {
  "Reported new cases of Ebola per week, Guinea, Liberia and Sierra Leone, March 2014 to July 2015"
} else {
  "New cases of Ebola per week of symptom onset, Guinea, Liberia and Sierra Leone, March 2014 to July 2015"
}
y_lab <- if (opts$date == "report") "Reported no. of new cases of Ebola per week" else
  "No. of new cases of Ebola per week of onset"

# English month names whatever the system locale (format "%b" follows it).
month_lab <- function(x) {
  mon <- month.abb[as.integer(format(x, "%m"))]
  ifelse(format(x, "%m") == "01" | x == min(x, na.rm = TRUE),
         paste0(mon, "\n", format(x, "%Y")), mon)
}
# ggplot2 3.5 moved in-panel legends to legend.position.inside.
legend_inside <- if (packageVersion("ggplot2") >= "3.5.0") {
  theme(legend.position = "inside", legend.position.inside = c(0.88, 0.80))
} else {
  theme(legend.position = c(0.88, 0.80))
}
p <- ggplot(counts, aes(week_start, plotted, linetype = country)) +
  geom_line(colour = BLUE, linewidth = 0.75) +
  geom_text(data = labels_df, aes(label = country), colour = INK, size = 3.3,
            vjust = -0.7, show.legend = FALSE) +
  scale_linetype_manual(values = c(Guinea = "solid", Liberia = "longdash", `Sierra Leone` = "22"),
                        name = NULL) +
  scale_x_date(breaks = seq(as.Date("2014-03-01"), as.Date("2015-07-01"), by = "month"),
               labels = month_lab) +
  scale_y_continuous(breaks = seq(0, ymax, 100), labels = function(x) fmt(x)) +
  coord_cartesian(xlim = WINDOW, ylim = c(0, ymax * 1.06), expand = FALSE) +
  labs(title = title, x = NULL, y = y_lab, caption = caption) +
  theme_classic(base_size = 11) +
  theme(plot.title = element_text(colour = INK, face = "bold", size = 12),
        plot.title.position = "plot",
        plot.caption = element_text(colour = INK2, hjust = 0, size = 8, lineheight = 1.15),
        plot.caption.position = "plot",
        axis.title.y = element_text(colour = INK2, size = 9.5),
        axis.text = element_text(colour = INK2, size = 9),
        axis.line = element_line(colour = INK, linewidth = 0.4),
        axis.ticks = element_line(colour = INK, linewidth = 0.4),
        axis.ticks.length = unit(-3, "pt"),
        legend.text = element_text(colour = INK, size = 9.5),
        legend.key.width = unit(26, "pt"),
        plot.margin = margin(10, 14, 8, 10)) +
  legend_inside

# Build the plot before writing anything, so an error cannot leave a partial
# file. pdf(NULL) gives it a device that writes nothing (the default device
# would leave an Rplots.pdf in the working folder).
pdf(NULL)
invisible(ggplotGrob(p))
invisible(dev.off())
dir.create(dirname(out), showWarnings = FALSE, recursive = TRUE)
ggsave(paste0(out, ".png"), p, width = 10, height = 6.2, dpi = 200, bg = "white")
con <- file(paste0(out, ".csv"), open = "wb")  # "\n" line endings everywhere
write.csv(transform(counts, week_start = format(week_start, "%Y-%m-%d")), con, row.names = FALSE)
close(con)

cat(sprintf("wrote %s.png and %s.csv (date=%s, cases=%s, smooth=%s)\n",
            out, out, opts$date, opts$cases, opts$smooth))
for (i in seq_len(nrow(peaks)))
  cat(sprintf("  %-12s plotted peak %4.0f in week of %s (raw max %d)\n", peaks$country[i],
              peaks$plotted[i], format(peaks$week_start[i]),
              max(counts$cases[counts$country == peaks$country[i]])))
