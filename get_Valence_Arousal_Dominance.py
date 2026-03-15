import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
AVD_PATH = os.path.join(BASE_DIR, 'Arousal_Valence_Dominance.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_arousal_valence_dominance.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading data files...")
try:
    df_words = pd.read_csv(DICT_PATH)
    # Reading the affective norms (Warriner et al.)
    df_avd = pd.read_csv(AVD_PATH, low_memory=False)
    print(f"✅ Loaded dictionary ({len(df_words)} words).")
    print(f"✅ Loaded Affective Norms ({len(df_avd)} entries).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. SELECT GENDER-SPECIFIC COLUMNS
# ==========================================
print("Step 2: Segregating Male and Female scores...")

# Standardize columns for merging
df_words['match_word'] = df_words['Word_String'].str.lower()
df_avd['match_word'] = df_avd['Word'].str.lower()

# We want the Mean scores specifically for Males (M) and Females (F)
# V = Valence, A = Arousal, D = Dominance
target_columns = [
    'match_word', 
    'V.Mean.M', 'V.Mean.F', 
    'A.Mean.M', 'A.Mean.F', 
    'D.Mean.M', 'D.Mean.F'
]

# Keep only the first occurrence if there are duplicates in the norms file
df_avd_clean = df_avd[target_columns].drop_duplicates(subset=['match_word'])

# ==========================================
# 4. MERGE & PROGRESS CHECK
# ==========================================
print("Step 3: Merging affective properties with your word list...")
final_df = pd.merge(df_words, df_avd_clean, on='match_word', how='left')

# Drop the temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Calculate Match Rate
missing = final_df['V.Mean.M'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("EXTRACTION COMPLETE")
print(f"Words in your study:  {len(final_df)}")
print(f"Words matched:         {found}")
print(f"Words missing data:    {missing}")
print("="*50)

# ==========================================
# 5. SAVE
# ==========================================
final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ File saved to: {OUTPUT_PATH}")

if missing > 0:
    print(f"Note: {missing} words will have blank values for affective properties.")