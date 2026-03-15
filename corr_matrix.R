## =========================
## CORRELATION MATRIX SCRIPT
## with BH-FDR + significance outlines
## =========================

## 1) PACKAGES (install if missing, then load)
req_pkgs <- c("Hmisc", "corrplot", "dplyr", "purrr")

to_install <- req_pkgs[!req_pkgs %in% rownames(installed.packages())]
if (length(to_install) > 0) install.packages(to_install)

library(Hmisc)
library(corrplot)
library(dplyr)
library(purrr)

## 2) SET WORKING DIRECTORY
setwd("C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results")

## 3) FIND INPUT FILES
file_list <- list.files(pattern = "^PROP_.*\\.csv$", full.names = TRUE)
message("Files found: ", length(file_list))
if (length(file_list) == 0) stop("No PROP_*.csv files found. Check setwd() and filenames.")

## 4) READ + MERGE ALL FILES
dfs <- lapply(file_list, function(f) {
  read.csv(f, stringsAsFactors = FALSE, check.names = TRUE)
})

# Require join keys
has_keys <- vapply(dfs, function(x) all(c("Word_ID", "Word_String") %in% names(x)), logical(1))
if (!all(has_keys)) {
  bad <- basename(file_list[!has_keys])
  stop("These files are missing Word_ID and/or Word_String: ", paste(bad, collapse = ", "))
}

master_df <- purrr::reduce(
  dfs,
  function(x, y) dplyr::full_join(x, y, by = c("Word_ID", "Word_String"))
)

## 5) WARN ABOUT DUPLICATE PROPERTY COLUMNS (.x/.y)
dup_suffix_cols <- grep("\\.(x|y)$", names(master_df), value = TRUE)
if (length(dup_suffix_cols) > 0) {
  message("WARNING: duplicate columns created by joins (e.g., .x/.y):")
  message(paste(dup_suffix_cols, collapse = ", "))
  message("Fix by ensuring each PROP file has unique property column names.")
}

## 6) SELECT NUMERIC PROPERTIES
numeric_data <- master_df[, vapply(master_df, is.numeric, logical(1)), drop = FALSE]
if ("Word_ID" %in% names(numeric_data)) numeric_data$Word_ID <- NULL

message("Numeric columns retained: ", ncol(numeric_data))
message("Rows available: ", nrow(numeric_data))
message("Complete rows (listwise): ", sum(stats::complete.cases(numeric_data)))

## 7) CORRELATION (pairwise complete obs; do NOT na.omit)
res <- Hmisc::rcorr(as.matrix(numeric_data), type = "pearson")

## 8) MULTIPLE COMPARISONS (BH-FDR)
p_adj <- matrix(
  stats::p.adjust(res$P, method = "BH"),
  nrow = nrow(res$P),
  dimnames = dimnames(res$P)
)

## 9) PLOT BASE MATRIX (no stars)
plt <- corrplot::corrplot(
  res$r,
  method = "color",
  type = "upper",
  order = "hclust",
  p.mat = p_adj,
  sig.level = 0.05,
  insig = "blank",               # don't show star labels
  tl.col = "black",
  tl.srt = 45,
  title = "Feature Correlation Matrix (BH-FDR)",
  addCoef.col = "black",
  number.cex = 0.7
)

## 10) OUTLINE SIGNIFICANT CELLS WITH 3 THICKNESSES
# Extract plotted cell positions from corrplot return
pos <- plt$corrPos

# Keep only correlation cells if this field exists (version-dependent)
if ("isCorr" %in% names(pos)) pos <- pos[pos$isCorr, ]

# Pull adjusted p for each plotted cell (by row/col names)
pvals <- mapply(function(rn, cn) p_adj[rn, cn], pos$rn, pos$cn)

# Thickness mapping
lwd <- ifelse(pvals < 0.001, 3,
       ifelse(pvals < 0.01,  2,
       ifelse(pvals < 0.05,  1, NA)))

keep <- !is.na(lwd)

rect(
  xleft   = pos$x[keep] - 0.5,
  ybottom = pos$y[keep] - 0.5,
  xright  = pos$x[keep] + 0.5,
  ytop    = pos$y[keep] + 0.5,
  border  = "black",
  lwd     = lwd[keep]
)

## 11) OPTIONAL: SAVE MATRICES
# write.csv(res$r, "correlation_matrix_r.csv", row.names = TRUE)
# write.csv(p_adj, "correlation_matrix_p_BH.csv", row.names = TRUE)
