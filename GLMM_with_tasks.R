library(lme4)
library(broom.mixed)
library(knitr)
library(kableExtra)


# 1. Load data
df <- read.csv("C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Final_Model_Data.csv")

# 2. FILTER: keep only task-encoded trials (Task_ID 0/1), exclude -1
df <- subset(df, Task_ID %in% c(0, 1))

# 3. Code Task as a single binary factor (reference = Size)
df$Task <- factor(df$Task_ID, levels = c(0, 1), labels = c("Size", "Animacy"))

# (Optional but recommended) Ensure IDs are factors for random effects
df$Subject_ID <- factor(df$Subject_ID)
df$Word_ID    <- factor(df$Word_ID)
df$Sex        <- factor(df$Sex)

# 4. Pre-process and Scale (Z-score predictors)
df$CD_Z       <- as.numeric(scale(df$Lg10CD))
df$AoA_Z      <- as.numeric(scale(df$AoA))
df$Conc_Z     <- as.numeric(scale(df$Concreteness))
df$SZ_Z       <- as.numeric(scale(df$SZ))
df$AN_Z       <- as.numeric(scale(df$AN))
df$Orth_N_Z   <- as.numeric(scale(df$Orthographic_N))
df$Prev_Z     <- as.numeric(scale(df$Prevalence_US))
df$Sem_Feat_Z <- as.numeric(scale(df$Semantic_Features))
df$Perc_Str_Z <- as.numeric(scale(df$Perceptual_Strength))
df$Act_Str_Z  <- as.numeric(scale(df$Action_Strength))
df$Lett_Z     <- as.numeric(scale(df$Letters))
df$Syll_Z     <- as.numeric(scale(df$Syllables))

# Sex-specific affective norms
df$V_M_Z <- as.numeric(scale(df$V.Mean.M))
df$A_M_Z <- as.numeric(scale(df$A.Mean.M))
df$D_M_Z <- as.numeric(scale(df$D.Mean.M))

df$V_F_Z <- as.numeric(scale(df$V.Mean.F))
df$A_F_Z <- as.numeric(scale(df$A.Mean.F))
df$D_F_Z <- as.numeric(scale(df$D.Mean.F))

# 5. Split dataset by participant sex (as you already do)
df_male   <- subset(df, Sex == "M")
df_female <- subset(df, Sex == "F")

# 6. Define formulas (Task added as a single predictor)
formula_male <- Recalled ~ Task + CD_Z + AoA_Z + Conc_Z + SZ_Z + AN_Z +
  V_M_Z + A_M_Z + D_M_Z +
  Orth_N_Z + Prev_Z + Sem_Feat_Z + Perc_Str_Z + Act_Str_Z +
  Lett_Z + Syll_Z +
  (1 | Subject_ID) + (1 | Word_ID)

formula_female <- Recalled ~ Task + CD_Z + AoA_Z + Conc_Z + SZ_Z + AN_Z +
  V_F_Z + A_F_Z + D_F_Z +
  Orth_N_Z + Prev_Z + Sem_Feat_Z + Perc_Str_Z + Act_Str_Z +
  Lett_Z + Syll_Z +
  (1 | Subject_ID) + (1 | Word_ID)

# 7. Fit models
cat("Fitting Male Model...\n")
model_male <- glmer(
  formula_male, data = df_male, family = binomial,
  control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
)

cat("Fitting Female Model...\n")
model_female <- glmer(
  formula_female, data = df_female, family = binomial,
  control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
)

# 8. Summaries
summary(model_male)
summary(model_female)

# 9. Odds ratios for fixed effects
exp(fixef(model_male))
exp(fixef(model_female))

# 10. export to html

html_male <- tidy(model_male, effects = "fixed") |>
  transform(OR = exp(estimate))

male_table <- kable(
  html_male,
  format = "html",
  digits = 3,
  caption = "GLMM Fixed Effects – Male Participants"
) |>
  kable_styling(full_width = FALSE)

save_kable(
  male_table,
  "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/GLMM_Male_Model.html"
)
