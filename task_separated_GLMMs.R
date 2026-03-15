# ==============================================================================
# 6 GLMM Models: Sex (M/F) x Condition (Size, Animacy, No Task)
# FIXED: Residuals type and Summary output
# ==============================================================================

library(lme4)
library(dplyr)
library(readr)

# 1. Load Data
path <- "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Final_Model_Data.csv"
df <- read_csv(path, show_col_types = FALSE)

# 2. Data Cleaning & Abbreviations
df_clean <- df %>%
  mutate(
    Sex = trimws(as.character(Sex)),
    Task_Numeric = case_when(
      Task_ID == 1 ~ -1, # Size
      Task_ID == 2 ~ 1,  # Animacy
      TRUE ~ 0
    )
  ) %>%
  rename(
    AO = AoA, CD = Lg10CD, CX = Concreteness, ON = Orthographic_N,
    PV = Prevalence_US, SF = Semantic_Features, PS = Perceptual_Strength,
    AS = Action_Strength, LL = Letters, SL = Syllables,
    SZ = SZ, AN = AN
  )

# 3. Define Predictor Maps (No Word Frequency)
preds_common <- c("AO", "CD", "CX", "ON", "SZ", "AN", "PV", "SF", "PS", "AS", "LL", "SL")
preds_m_map <- c(preds_common, "VA" = "V.Mean.M", "AR" = "A.Mean.M", "DO" = "D.Mean.M")
preds_f_map <- c(preds_common, "VA" = "V.Mean.F", "AR" = "A.Mean.F", "DO" = "D.Mean.F")

# 4. Model Function
run_segmented_model <- function(data_subset, is_male, include_task = TRUE) {
  target_map <- if(is_male) preds_m_map else preds_f_map
  
  # Scaling
  data_scaled <- data_subset %>%
    mutate(across(all_of(unname(target_map)), ~ as.vector(scale(.))))
  
  # Formula
  formula_base <- paste(unname(target_map), collapse = " + ")
  if(include_task) { formula_base <- paste0(formula_base, " + Task_Numeric") }
  
  formula_final <- as.formula(paste0("Recalled ~ ", formula_base, " + (1 | Subject_ID) + (1 | Word_ID)"))
  
  # Run Model
  model <- glmer(formula_final, data = data_scaled, family = binomial, 
                 control = glmerControl(optimizer = "bobyqa"))
  return(model)
}

# 5. Execute and Save
conditions <- list(
  list(s = "M", t = 1, name = "Male_Size"),
  list(s = "M", t = 2, name = "Male_Animacy"),
  list(s = "M", t = 0, name = "Male_NoTask"),
  list(s = "F", t = 1, name = "Female_Size"),
  list(s = "F", t = 2, name = "Female_Animacy"),
  list(s = "F", t = 0, name = "Female_NoTask")
)

folder <- "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/"

for (cond in conditions) {
  cat("\nProcessing:", cond$name, "...")
  sub_df <- df_clean %>% filter(Sex == cond$s, Task_ID == cond$t)
  
  if(nrow(sub_df) == 0) next
  
  model <- run_segmented_model(sub_df, is_male = (cond$s == "M"), include_task = (cond$t != 0))
  
  # --- 1. Fixed Effects ---
  coefs <- as.data.frame(summary(model)$coefficients)
  colnames(coefs) <- c("Estimate", "SE", "z_value", "p_value")
  coefs$Sig <- case_when(
    coefs$p_value < 0.01 ~ "***",
    coefs$p_value < 0.05 ~ "**",
    coefs$p_value < 0.1  ~ "*",
    TRUE ~ ""
  )
  write.csv(coefs, paste0(folder, cond$name, "_FixedEffects.csv"))
  
  # --- 2. Random Effects ---
  re <- as.data.frame(VarCorr(model))
  write.csv(re, paste0(folder, cond$name, "_RandomEffects.csv"))
  
  # --- 3. Residuals (FIXED ERROR HERE) ---
  # We use Pearson residuals and pass them to summary() correctly
  resids_vector <- residuals(model, type = "pearson")
  resids_summary <- summary(resids_vector)
  
  capture.output(print(resids_summary), file = paste0(folder, cond$name, "_Residuals.txt"))
}

cat("\n✅ Success! All 6 models and diagnostics are exported.")