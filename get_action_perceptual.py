import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
LANCASTER_PATH = os.path.join(BASE_DIR, 'Lancaster norms.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_sensorimotor_lancaster.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading Word Dictionary and Lancaster Norms...")
try:
    df_words = pd.read_csv(DICT_PATH)
    df_lancaster = pd.read_csv(LANCASTER_PATH)
    print(f"✅ Loaded Lancaster Norms ({len(df_lancaster)} words).")
except FileNotFoundError as e:
    print(f"❌ Error: {e}")
    sys.exit()

# ==========================================
# 3. EXTRACT AND CLEAN SENSORIMOTOR DATA
# ==========================================
print("Step 2: Processing Max Strengths...")

# We only need the Word and the two Max Strength columns
df_subset = df_lancaster[['Word', 'Max_strength.perceptual', 'Max_strength.action']].copy()

# Standardize column names for your master file
df_subset = df_subset.rename(columns={
    'Max_strength.perceptual': 'Perceptual_Strength',
    'Max_strength.action': 'Action_Strength'
})

# Standardize words for matching (lowercase)
df_subset['match_word'] = df_subset['Word'].str.lower()

# Remove any duplicates in the norms file (keeping first instance)
df_subset = df_subset.drop_duplicates(subset=['match_word'])

# ==========================================
# 4. MERGE WITH DICTIONARY
# ==========================================
print("Step 3: Merging with word dictionary...")
df_words['match_word'] = df_words['Word_String'].str.lower()

# Merge
final_df = pd.merge(df_words, df_subset[['match_word', 'Perceptual_Strength', 'Action_Strength']], 
                     on='match_word', how='left')

# Drop the temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting progress
missing_p = final_df['Perceptual_Strength'].isna().sum()
missing_a = final_df['Action_Strength'].isna().sum()
found = len(final_df) - missing_p

print("\n" + "="*50)
print("LANCASTER SENSORIMOTOR EXTRACTION COMPLETE")
print(f"Total Dictionary Words: {len(final_df)}")
print(f"Successfully Matched:   {found}")
print(f"Missing Perceptual:     {missing_p}")
print(f"Missing Action:         {missing_a}")
print("="*50)

# ==========================================
# 5. SAVE
# ==========================================
final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ File saved to: {OUTPUT_PATH}")