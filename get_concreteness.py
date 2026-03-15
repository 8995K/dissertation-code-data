import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
CONC_PATH = os.path.join(BASE_DIR, 'Concreteness data.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_concreteness.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading data files...")
try:
    df_words = pd.read_csv(DICT_PATH)
    # Brysbaert et al. norms
    df_conc = pd.read_csv(CONC_PATH)
    print(f"✅ Loaded dictionary ({len(df_words)} words).")
    print(f"✅ Loaded Concreteness Norms ({len(df_conc)} entries).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
print("Step 2: Preparing columns...")

# Standardize word columns for matching
df_words['match_word'] = df_words['Word_String'].str.lower()
df_conc['match_word'] = df_conc['Word'].str.lower()

# Select Word and Mean Concreteness (Conc.M)
# We rename it to 'Concreteness' for clarity
df_conc_subset = df_conc[['match_word', 'Conc.M']].rename(columns={'Conc.M': 'Concreteness'})

# Handle duplicates (e.g., if a word appears twice in the norms)
df_conc_subset = df_conc_subset.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & PROGRESS CHECK
# ==========================================
print("Step 3: Merging Concreteness values...")
final_df = pd.merge(df_words, df_conc_subset, on='match_word', how='left')

# Drop temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting
missing = final_df['Concreteness'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("CONCRETENESS EXTRACTION COMPLETE")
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
    print(f"Note: {missing} words will have blank Concreteness values.")