import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
GLASGOW_PATH = os.path.join(BASE_DIR, 'Glasgow norms.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_genderassoc.csv')

# ==========================================
# 2. LOAD DATA
# ==========================================
print("Step 1: Loading Glasgow Norms...")
try:
    df_words = pd.read_csv(DICT_PATH)
    
    # Glasgow Norms have a double header (Category on top, Mean/SD/N below)
    # We load it and then simplify the columns.
    df_gn = pd.read_csv(GLASGOW_PATH, header=[0, 1])
    print(f"✅ Loaded Glasgow Norms ({len(df_gn)} words).")
except FileNotFoundError as e:
    print(f"❌ Error: Could not find file. {e}")
    sys.exit()

# ==========================================
# 3. EXTRACT GENDER COLUMNS
# ==========================================
print("Step 2: Extracting Gender Association...")

# The Words are in the first column, GEND Mean is in the 'GEND' -> 'M' column
# We reset indices/flatten columns for easier matching
df_gender = pd.DataFrame()
df_gender['match_word'] = df_gn.iloc[:, 0].str.lower() # First column is 'Words'
df_gender['Gender_Assoc'] = df_gn[('GEND', 'M')]     # Column for Mean Gender

# Remove duplicates in the norms
df_gender = df_gender.groupby('match_word').first().reset_index()

# ==========================================
# 4. MERGE WITH DICTIONARY
# ==========================================
print("Step 3: Merging with word dictionary...")
df_words['match_word'] = df_words['Word_String'].str.lower()

final_df = pd.merge(df_words, df_gender, on='match_word', how='left')

# Drop temporary matching column
final_df = final_df.drop(columns=['match_word'])

# Reporting
missing = final_df['Gender_Assoc'].isna().sum()
found = len(final_df) - missing

print("\n" + "="*50)
print("GENDER ASSOCIATION EXTRACTION COMPLETE")
print(f"Total Words:     {len(final_df)}")
print(f"Matched:         {found}")
print(f"Missing:         {missing}")
print("="*50)

# ==========================================
# 5. SAVE
# ==========================================
final_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ File saved as: {OUTPUT_PATH}")