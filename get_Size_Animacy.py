import pandas as pd
import os
import glob
import re

# ==========================================
# 1. SETUP PATHS
# ==========================================
BASE_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation'
LTPFR_DIR = os.path.join(BASE_DIR, 'ltpFR') 
DICT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'word_id_dictionary.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Analysis_Results', 'PROP_peers_size_animacy2.csv')

log_files = glob.glob(os.path.join(LTPFR_DIR, "**", "session.log"), recursive=True)
data_collection = []

print(f"✅ Processing {len(log_files)} logs with duplicate protection...")

# ==========================================
# 2. LOG PARSING WITH SUBJECT TRACKING
# ==========================================
for log_path in log_files:
    # Extract Subject and Session from path to ensure uniqueness
    # Example path: .../LTP001/session_0/session.log
    parts_path = log_path.split(os.sep)
    sub_id = parts_path[-3] if len(parts_path) > 3 else "Unknown"
    sess_id = parts_path[-2] if len(parts_path) > 2 else "0"
    
    try:
        with open(log_path, 'r', errors='ignore') as f:
            for line in f:
                if 'FR_PRES' in line:
                    p = line.split()
                    if len(p) >= 8:
                        word = p[4].lower()
                        task_id = p[6]
                        try:
                            resp = int(p[7])
                            if resp == -999: continue
                            
                            # Add identifiers so we can drop duplicates later
                            data_collection.append({
                                'Sub_Sess': f"{sub_id}_{sess_id}",
                                'Word': word, 
                                'Task': f"TASK_{task_id}", 
                                'Response': resp
                            })
                        except ValueError:
                            continue 
    except:
        continue

# ==========================================
# 3. THE "DE-DUPLICATION" STEP
# ==========================================
df_all = pd.DataFrame(data_collection)

# This is the magic line: it keeps only the LATEST response 
# for a specific word from a specific person in a specific session.
df_unique = df_all.drop_duplicates(subset=['Sub_Sess', 'Word', 'Task'], keep='last')

print(f"Removed {len(df_all) - len(df_unique)} duplicate entries.")

# ==========================================
# 4. FINAL AGGREGATION
# ==========================================
# Now the mean will mathematically NEVER exceed 1.00
df_pivot = df_unique.groupby(['Word', 'Task'])['Response'].mean().unstack().reset_index()
df_pivot = df_pivot.rename(columns={'TASK_0': 'Prop_Task_0', 'TASK_1': 'Prop_Task_1'})

# Merge with Dictionary
df_words = pd.read_csv(DICT_PATH)
df_words['match_word'] = df_words['Word_String'].str.lower()
final_df = pd.merge(df_words, df_pivot, left_on='match_word', right_on='Word', how='left')
final_df = final_df.drop(columns=['match_word', 'Word'])

final_df.to_csv(OUTPUT_PATH, index=False)
print(f"✅ SUCCESS: Cleaned file saved. Max value is now: {final_df['Prop_Task_0'].max()}")