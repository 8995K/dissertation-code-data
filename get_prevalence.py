import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
PREV_PATH = os.path.join(BASE_DIR, 'English_Word_Prevalences.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_prevalence.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Loading word list and Prevalence database...")

if not os.path.exists(DICT_PATH):
    print(f"❌ Error: Word dictionary not found at {DICT_PATH}")
    sys.exit()

if not os.path.exists(PREV_PATH):
    print(f"❌ Error: Prevalence file not found at {PREV_PATH}")
    sys.exit()

df_words = pd.read_csv(DICT_PATH)
df_prev = pd.read_csv(PREV_PATH)

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
# Standardize both to lowercase to ensure 'Apple' matches 'apple'
df_words['match_word'] = df_words['Word_String'].str.lower()
df_prev['match_word'] = df_prev['Word'].str.lower()

# Keep only the columns needed
# We are taking 'Prevalence_US' as requested
df_prev = df_prev[['match_word', 'Prevalence_US']]

# Handle duplicates in the prevalence file if any exist
df_prev = df_prev.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & CLEANUP
# ==========================================
print("Merging US Prevalence measures...")
final_df = pd.merge(df_words, df_prev, on='match_word', how='left')

# Drop the temporary matching column
final_df = final_df.drop(columns=['match_word'])

# ==========================================
# 5. REPORT & SAVE
# ==========================================
missing = final_df[final_df['Prevalence_US'].isna()]
print("\n" + "="*40)
print("PREVALENCE MERGE COMPLETE")
print(f"Total words in your list: {len(final_df)}")
print(f"Successfully matched:      {len(final_df) - len(missing)}")
print(f"Missing prevalence data:  {len(missing)}")
print("="*40)

if not missing.empty:
    print("\n⚠️ The following words were not found in the Prevalence database:")
    print(missing['Word_String'].tolist()[:20], "... (and more)")

# Save the final file
final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Prevalence properties saved to: {OUTPUT_PATH}")