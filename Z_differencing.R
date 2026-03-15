# ==============================================================================
# Statistical Comparison of Male vs Female Regression Coefficients (Z-Test)
# ==============================================================================

library(dplyr)
library(tidyr)

# 1. Load the results from CSV files
# Ensure these paths match local computer
male_path   <- "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Male female model results.xlsx - Male model.csv"
female_path <- "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Male female model results.xlsx - Female model.csv"

df_male   <- read.csv(male_path)
df_female <- read.csv(female_path)

# 2. Rename predictors to allow a clean join
# We rename sex-specific affective norms to generic names (Valence, Arousal, Dominance)
# so the models can be compared directly.
df_male <- df_male %>%
  mutate(Predictor = case_when(
    Predictor == "V_M_Z" ~ "Valence_Z",
    Predictor == "A_M_Z" ~ "Arousal_Z",
    Predictor == "D_M_Z" ~ "Dominance_Z",
    TRUE ~ Predictor
  )) %>%
  select(Predictor, Beta_M = Estimate..log.odds., SE_M = SE)

df_female <- df_female %>%
  mutate(Predictor = case_when(
    Predictor == "V_F_Z" ~ "Valence_Z",
    Predictor == "A_F_Z" ~ "Arousal_Z",
    Predictor == "D_F_Z" ~ "Dominance_Z",
    TRUE ~ Predictor
  )) %>%
  select(Predictor, Beta_F = Estimate..log.odds., SE_F = SE)

# 3. Join the tables
comparison_df <- inner_join(df_male, df_female, by = "Predictor")

# 4. Calculate Z-difference and P-values
# Formula: Z = (Beta1 - Beta2) / sqrt(SE1^2 + SE2^2)
comparison_df <- comparison_df %>%
  mutate(
    Z_diff = (Beta_M - Beta_F) / sqrt(SE_M^2 + SE_F^2),
    p_val  = 2 * (1 - pnorm(abs(Z_diff)))
  ) %>%
  mutate(
    Significance = case_when(
      p_val < .001 ~ "***",
      p_val < .01  ~ "**",
      p_val < .05  ~ "*",
      p_val < .1   ~ ".",
      TRUE         ~ "ns"
    )
  )

# 5. Format and Save
comparison_df <- comparison_df %>%
  select(Predictor, Beta_M, Beta_F, Z_diff, p_val, Significance) %>%
  arrange(desc(abs(Z_diff)))

print(comparison_df)

# Save to CSV
write.csv(comparison_df, "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Sex_Comparison_Z_Tests.csv", row.names = FALSE)