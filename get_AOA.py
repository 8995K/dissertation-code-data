import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
AOA_PATH = os.path.join(BASE_DIR, 'AOA data.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_AOA.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading data files...")
try:
    df_words = pd.read_csv(DICT_PATH)
    # The AOA file uses 'Rating.Mean' for the age score
    df_aoa = pd.read_csv(AOA_PATH)
    print(f"✅ Loaded dictionary ({len(df_words)} words).")
    print(f"✅ Loaded AoA Norms ({len(df_aoa)} entries).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
print("Step 2: Preparing columns...")

# Standardize word columns for matching
df_words['match_word'] = df_words['Word_String'].str.lower()
df_aoa['match_word'] = df_aoa['Word'].str.lower()

# We only need the Word and the Mean Rating
df_aoa_subset = df_aoa[['match_word', 'Rating.Mean']].rename(columns={'Rating.Mean': 'AoA'})

# Handle duplicates in the AoA norms if any
df_aoa_subset = df_aoa_subset.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & PROGRESS CHECK
# ==========================================
print("Step 3: Merging AoA values...")
final_df = pd.merge(df_words, df_aoa_subset, on='match_word', how='left')

# Drop temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting
missing = final_df['AoA'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("AOA EXTRACTION COMPLETE")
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
    print(f"Note: {missing} words will have blank AoA values.")