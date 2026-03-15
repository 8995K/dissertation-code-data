import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
SEM_PATH = os.path.join(BASE_DIR, 'Semantic features data.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_semantic_features.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading data files...")
try:
    df_words = pd.read_csv(DICT_PATH)
    # Load Buchanan et al. (2019) semantic data
    df_sem = pd.read_csv(SEM_PATH)
    print(f"✅ Loaded dictionary ({len(df_words)} words).")
    print(f"✅ Loaded Semantic Database ({len(df_sem)} entries).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
print("Step 2: Matching by Cue word...")

# Standardize word columns for matching
df_words['match_word'] = df_words['Word_String'].str.lower()
df_sem['match_word'] = df_sem['CUE'].str.lower()

# We want the QSS column (Number of features)
df_sem_subset = df_sem[['match_word', 'QSS']].rename(columns={'QSS': 'Semantic_Features'})

# Remove duplicates in the norms database
df_sem_subset = df_sem_subset.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & PROGRESS CHECK
# ==========================================
print("Step 3: Merging Semantic Feature counts...")
final_df = pd.merge(df_words, df_sem_subset, on='match_word', how='left')

# Drop temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting
missing = final_df['Semantic_Features'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("SEMANTIC FEATURES EXTRACTION COMPLETE")
print(f"Total Words Processed: {len(final_df)}")
print(f"Successfully Matched:  {found}")
print(f"Missing from Norms:    {missing}")
print("="*50)

# ==========================================
# 5. SAVE
# ==========================================
final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Final file saved to: {OUTPUT_PATH}")

if missing > 0:
    print(f"Note: {missing} words were not in the Buchanan database.")