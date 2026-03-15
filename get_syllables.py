import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
CMU_PATH = os.path.join(BASE_DIR, 'cmudict.0.7a.txt')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_syllables_final.csv')

# ==========================================
# 2. PARSE CMU DICTIONARY
# ==========================================
print("Step 1: Parsing CMU Dictionary...")
cmu_ref = {}

if not os.path.exists(CMU_PATH):
    print(f"❌ Error: CMU file not found at {CMU_PATH}")
    print("Please ensure the file is named exactly 'cmudict.0.7a.txt' and is in the Dissertation folder.")
    sys.exit()

# We use latin-1 encoding because CMUdict sometimes contains special characters
with open(CMU_PATH, 'r', encoding='latin-1') as f:
    for line in f:
        # Skip comment lines
        if line.startswith(';;;'):
            continue
        
        parts = line.strip().split()
        if not parts:
            continue
            
        # The first part is the word (e.g., ABACK)
        word = parts[0].upper()
        
        # Handle variants like WORD(1), WORD(2) by stripping the parentheses
        # We generally take the first pronunciation encountered
        clean_word = word.split('(')[0]
        if clean_word in cmu_ref:
            continue
            
        # Count phonemes that end in a digit (0, 1, or 2)
        # These are the vowel sounds/syllable markers
        syllables = len([p for p in parts[1:] if p[-1].isdigit()])
        cmu_ref[clean_word] = syllables

# ==========================================
# 3. MATCH WITH YOUR WORD LIST
# ==========================================
print(f"Step 2: Loading your word dictionary from {DICT_PATH}...")
if not os.path.exists(DICT_PATH):
    print(f"❌ Error: Dictionary not found at {DICT_PATH}")
    sys.exit()

df = pd.read_csv(DICT_PATH)

def process_word(row):
    # Standardize to uppercase for matching
    w_str = str(row['Word_String']).upper()
    
    # 1. Count Syllables (from our CMU lookup)
    syl = cmu_ref.get(w_str, None)
    
    # 2. Count Letters (automatic)
    letters = len(w_str)
    
    return pd.Series([letters, syl])

print("Step 3: Calculating letters and syllables...")
df[['Letters', 'Syllables']] = df.apply(process_word, axis=1)

# ==========================================
# 4. REPORT & SAVE
# ==========================================
missing = df[df['Syllables'].isna()]
print("\n" + "="*40)
print("PROCESS COMPLETE")
print(f"Total words in pool: {len(df)}")
print(f"Syllables matched:   {len(df) - len(missing)}")
print(f"Missing from dict:   {len(missing)}")
print("="*40)

if not missing.empty:
    print("\n⚠️ The following words were not found in CMUdict.")
    print("They have been saved with a blank 'Syllables' column for you to fill manually:")
    print(missing['Word_String'].tolist())

# Save the final file
df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Final CSV saved to: {OUTPUT_PATH}")