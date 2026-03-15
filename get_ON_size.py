import pandas as pd
import os
import sys

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
SUBTLEX_PATH = os.path.join(BASE_DIR, 'SUBTLEXus74286wordstextversion.txt')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_orthographic_neighborhood.csv')

# ==========================================
# 2. LOAD REFERENCE LEXICON (SUBTLEX)
# ==========================================
print("Step 1: Loading SUBTLEX to build reference lexicon...")
try:
    # Use the 'Word' column from SUBTLEX as our list of "valid English words"
    df_sub = pd.read_csv(SUBTLEX_PATH, sep='\t', usecols=['Word'])
    # Clean and group by length for speed optimization
    lexicon = set(df_sub['Word'].dropna().str.lower())
    
    # Pre-sorting words by length makes the calculation MUCH faster
    words_by_len = {}
    for w in lexicon:
        l = len(w)
        if l not in words_by_len:
            words_by_len[l] = []
        words_by_len[l].append(w)
    
    print(f"✅ Lexicon ready with {len(lexicon)} words.")
except Exception as e:
    print(f"❌ Error loading SUBTLEX: {e}")
    sys.exit()

# ==========================================
# 3. CALCULATION LOGIC
# ==========================================
def calculate_n_size(target_word):
    target = target_word.lower()
    t_len = len(target)
    
    if t_len not in words_by_len:
        return 0
    
    count = 0
    # Only compare against words of the SAME length
    for candidate in words_by_len[t_len]:
        if candidate == target:
            continue
            
        # Check for exactly 1 difference
        diffs = 0
        for i in range(t_len):
            if target[i] != candidate[i]:
                diffs += 1
            if diffs > 1: # Optimization: stop checking if > 1 diff
                break
        
        if diffs == 1:
            count += 1
    return count

# ==========================================
# 4. RUN FOR YOUR WORDS
# ==========================================
print(f"Step 2: Calculating N-Size for your words...")
df_words = pd.read_csv(DICT_PATH)

# Use progress check (print every 100 words)
n_sizes = []
for i, row in df_words.iterrows():
    word = row['Word_String']
    n_sizes.append(calculate_n_size(word))
    
    if (i + 1) % 100 == 0:
        print(f"   Progress: {i+1}/{len(df_words)} words calculated...")

df_words['Orthographic_N'] = n_sizes

# ==========================================
# 5. SAVE
# ==========================================
df_words.to_csv(OUTPUT_PATH, index=False)
print("\n" + "="*40)
print(f"✅ SUCCESS: Saved to {OUTPUT_PATH}")
print(f"Average N-size in your list: {df_words['Orthographic_N'].mean():.2f}")
print("="*40)