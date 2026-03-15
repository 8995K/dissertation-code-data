# ==============================================================================
# VIF Multicollinearity Analysis - FIXED
# ==============================================================================

library(car)
library(dplyr)
library(readr)
library(knitr)
library(kableExtra)

# 1) Load data
path <- "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Final_Model_Data.csv"
df <- read_csv(path, show_col_types = FALSE)

# 2) Correct Mapping (Old Name = New Abbreviation)
# rename() syntax is: NEW_NAME = OLD_NAME
rename_map <- c(
  "AO"   = "AoA",
  "VA M" = "V.Mean.M",
  "VA F" = "V.Mean.F",
  "AR M" = "A.Mean.M",
  "AR F" = "A.Mean.F",
  "DO M" = "D.Mean.M",
  "DO F" = "D.Mean.F",
  "CX"   = "Concreteness",
  "WF"   = "Lg10WF",
  "CD"   = "Lg10CD",
  "ON"   = "Orthographic_N",
  "SZ"   = "SZ",
  "AN"   = "AN",
  "PV"   = "Prevalence_US",
  "SF"   = "Semantic_Features",
  "PS"   = "Perceptual_Strength",
  "AS"   = "Action_Strength",
  "LL"   = "Letters",
  "SL"   = "Syllables"
)

# 3) Prepare word-level data
word_df <- df %>%
  group_by(Word_ID) %>%
  summarise(across(all_of(unname(rename_map)), ~ mean(.x, na.rm = TRUE)), .groups = "drop") %>%
  rename(all_of(rename_map)) %>%
  select(all_of(names(rename_map))) %>%
  na.omit()

# 4) Handle "Aliased Coefficients"
# This checks for variables that are perfectly correlated and drops them 
# so the VIF calculation doesn't crash.
dummy_y <- rnorm(nrow(word_df))
full_model <- lm(dummy_y ~ ., data = word_df)

# Check for aliases
aliases <- attributes(alias(full_model)$Complete)$dimnames[[1]]
if(!is.null(aliases)) {
  cat("⚠️ Removing perfectly redundant variables to allow VIF calculation:", aliases, "\n")
  word_df <- word_df %>% select(-all_of(aliases))
  # Re-fit model without aliases
  model <- lm(dummy_y ~ ., data = word_df)
} else {
  model <- full_model
}

# 5) Calculate VIF
vif_vals <- vif(model)

# 6) Create the Final Table
vif_df <- data.frame(
  Property = names(vif_vals),
  VIF = round(as.numeric(vif_vals), 2),
  stringsAsFactors = FALSE
)

vif_df <- vif_df %>%
  mutate(Interpretation = case_when(
    VIF > 10 ~ "High Collinearity",
    VIF > 5  ~ "Moderate Collinearity",
    TRUE     ~ "Low/Acceptable"
  ))

# 7) Export to HTML
vif_html <- kable(vif_df, format = "html", escape = FALSE,
                  caption = "Variance Inflation Factor (VIF) Analysis") %>%
  kable_styling(full_width = FALSE, bootstrap_options = c("striped", "hover", "condensed")) %>%
  column_spec(2, bold = TRUE, color = ifelse(vif_df$VIF > 5, "red", "black"))

save_kable(vif_html, file = "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/VIF_Table.html")

cat("✅ VIF Analysis complete. Check the HTML file.")