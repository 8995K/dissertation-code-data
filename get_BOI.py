import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
BOI_PATH = os.path.join(BASE_DIR, 'BOI data.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_BOI.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading data files...")
try:
    df_words = pd.read_csv(DICT_PATH)
    # Pexman et al. (2019) BOI norms
    df_boi = pd.read_csv(BOI_PATH)
    print(f"✅ Loaded dictionary ({len(df_words)} words).")
    print(f"✅ Loaded BOI Norms ({len(df_boi)} entries).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
print("Step 2: Preparing columns...")

# Standardize word columns for matching
df_words['match_word'] = df_words['Word_String'].str.lower()
df_boi['match_word'] = df_boi['Word'].str.lower()

# We want the 'Mean' column for the BOI score
df_boi_subset = df_boi[['match_word', 'Mean']].rename(columns={'Mean': 'BOI'})

# Handle duplicates in the norms database
df_boi_subset = df_boi_subset.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & PROGRESS CHECK
# ==========================================
print("Step 3: Merging BOI values...")
final_df = pd.merge(df_words, df_boi_subset, on='match_word', how='left')

# Drop temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting
missing = final_df['BOI'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("BOI EXTRACTION COMPLETE")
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
    print(f"Note: {missing} words were not found in the BOI database.")