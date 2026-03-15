library(lme4)
library(lmerTest)

# 1. Load and Clean
df <- read.csv("C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Final_Model_Data.csv")
colnames(df) <- trimws(colnames(df))

# FILTER: Only include Size (0) and Animacy (1) tasks
# This excludes Task_ID -1 (No Task)
df <- subset(df, Task_ID != -1)

# 2. Select only the columns we need and drop rows with NAs
# This ensures SZ and AN are actually present for every trial
needed_cols <- c("Recalled", "Lg10CD", "AoA", "Concreteness", "SZ", "AN", 
                 "Orthographic_N", "Prevalence_US", "Semantic_Features", 
                 "Perceptual_Strength", "Action_Strength", "Letters", "Syllables",
                 "V.Mean.M", "A.Mean.M", "D.Mean.M", "V.Mean.F", "A.Mean.F", "D.Mean.F",
                 "Sex", "Subject_ID", "Word_ID")

df_clean <- df[, needed_cols]
df_clean <- na.omit(df_clean) # This removes any row missing SZ or AN

# 3. Scale the cleaned data
df_clean$CD_Z       <- scale(df_clean$Lg10CD)
df_clean$AoA_Z      <- scale(df_clean$AoA)
df_clean$Conc_Z     <- scale(df_clean$Concreteness)
df_clean$SZ_Z       <- scale(df_clean$SZ)
df_clean$AN_Z       <- scale(df_clean$AN)
df_clean$Orth_N_Z   <- scale(df_clean$Orthographic_N)
df_clean$Prev_Z     <- scale(df_clean$Prevalence_US)
df_clean$Sem_Feat_Z <- scale(df_clean$Semantic_Features)
df_clean$Perc_Str_Z <- scale(df_clean$Perceptual_Strength)
df_clean$Act_Str_Z  <- scale(df_clean$Action_Strength)
df_clean$Lett_Z     <- scale(df_clean$Letters)
df_clean$Syll_Z     <- scale(df_clean$Syllables)

# Affective Scaling
df_clean$V_M_Z <- scale(df_clean$V.Mean.M); df_clean$A_M_Z <- scale(df_clean$A.Mean.M); df_clean$D_M_Z <- scale(df_clean$D.Mean.M)
df_clean$V_F_Z <- scale(df_clean$V.Mean.F); df_clean$A_F_Z <- scale(df_clean$A.Mean.F); df_clean$D_F_Z <- scale(df_clean$D.Mean.F)

# 4. Split and Run
df_male <- subset(df_clean, Sex == "M")
df_female <- subset(df_clean, Sex == "F")

formula_male <- Recalled ~ CD_Z + AoA_Z + Conc_Z + SZ_Z + AN_Z + 
                V_M_Z + A_M_Z + D_M_Z + 
                Orth_N_Z + Prev_Z + Sem_Feat_Z + Perc_Str_Z + Act_Str_Z + 
                Lett_Z + Syll_Z + (1 | Subject_ID) + (1 | Word_ID)

model_male <- glmer(formula_male, data = df_male, family = binomial,
                    control = glmerControl(optimizer = "bobyqa", optCtrl=list(maxfun=2e5)))

summary(model_male)
summary(model_female)

# 8. Extract Odds Ratios for Reporting
exp(fixef(model_male))
exp(fixef(model_female))