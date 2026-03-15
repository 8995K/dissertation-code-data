import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
# The user specified the name without extension, likely .txt or .csv
SUBTLEX_PATH = os.path.join(BASE_DIR, 'SUBTLEXus74286wordstextversion.txt')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_properties_lexical.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Loading word list and SUBTLEX database...")

if not os.path.exists(DICT_PATH):
    print(f"❌ Error: Word dictionary not found at {DICT_PATH}")
    sys.exit()

# Try to find the SUBTLEX file (checking for common extensions if needed)
if not os.path.exists(SUBTLEX_PATH):
    # Fallback check for .csv if .txt isn't there
    SUBTLEX_PATH = os.path.join(BASE_DIR, 'SUBTLEXus74286wordstextversion.csv')
    if not os.path.exists(SUBTLEX_PATH):
        print(f"❌ Error: SUBTLEX file not found in {BASE_DIR}")
        sys.exit()

df_words = pd.read_csv(DICT_PATH)
# SUBTLEX is tab-separated as per user description
df_subtlex = pd.read_csv(SUBTLEX_PATH, sep='\t')

# ==========================================
# 3. PREPARE FOR MERGING
# ==========================================
# Standardize both to lowercase to ensure 'Apple' matches 'apple'
df_words['match_word'] = df_words['Word_String'].str.lower()
df_subtlex['match_word'] = df_subtlex['Word'].str.lower()

# Keep only the columns Madan used
cols_to_keep = ['match_word', 'Lg10WF', 'Lg10CD']
df_subtlex = df_subtlex[cols_to_keep]

# Handle duplicate entries in SUBTLEX (e.g., if 'apple' and 'Apple' both existed)
# We take the mean or first occurrence
df_subtlex = df_subtlex.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE & CLEANUP
# ==========================================
print("Merging lexical measures...")
final_df = pd.merge(df_words, df_subtlex, on='match_word', how='left')

# Drop the temporary matching column
final_df = final_df.drop(columns=['match_word'])

# ==========================================
# 5. REPORT & SAVE
# ==========================================
missing = final_df[final_df['Lg10WF'].isna()]
print("\n" + "="*40)
print("LEXICAL MERGE COMPLETE")
print(f"Total words in your list: {len(final_df)}")
print(f"Successfully matched:      {len(final_df) - len(missing)}")
print(f"Missing from SUBTLEX:     {len(missing)}")
print("="*40)

if not missing.empty:
    print("\n⚠️ The following words were not found in SUBTLEX-US:")
    print(missing['Word_String'].tolist()[:20], "... (and more)")

final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Lexical properties saved to: {OUTPUT_PATH}")