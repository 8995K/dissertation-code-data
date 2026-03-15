import os
import pandas as pd

# ==========================================
# 1. SETUP PATHS
# ==========================================
DATA_DIR = r'C:\Users\aalfi\OneDrive\Documents\Dissertation\ltpFR'
PARTICIPANTS_FILE = r"C:\Users\aalfi\Downloads\participants.txt"
# Saving specifically to your Documents folder to ensure it's found
OUTPUT_FILE = r'C:\Users\aalfi\OneDrive\Documents\under_30_no_task_scores.csv'

# ==========================================
# 2. LOAD & CLEAN METADATA
# ==========================================
# Load tab-separated file
df_meta = pd.read_csv(PARTICIPANTS_FILE, sep='\t')

# Remove N/A rows and filter for Age < 30
df_meta = df_meta.dropna(subset=['participant_id', 'age', 'sex'])
df_young = df_meta[df_meta['age'] < 30].copy()

# Prepare ID list (matching folder names by removing 'sub-')
df_young['folder_id'] = df_young['participant_id'].str.replace('sub-', '')
young_subj_dict = dict(zip(df_young['folder_id'], df_young['participant_id']))

print(f"Starting analysis for {len(df_young)} valid participants...")

# ==========================================
# 3. CALCULATE "NO-TASK" PERFORMANCE
# ==========================================
results = []

for folder_id in young_subj_dict.keys():
    subj_path = os.path.join(DATA_DIR, folder_id)
    if not os.path.exists(subj_path):
        continue
    
    total_pres_no_task = 0
    total_rec_no_task = 0
    
    for sess in os.listdir(subj_path):
        sess_path = os.path.join(subj_path, sess)
        if not os.path.isdir(sess_path): continue
        
        # Get Recalled items from .par files
        recalled_items = set()
        for f in os.listdir(sess_path):
            if f.endswith('.par'):
                with open(os.path.join(sess_path, f), 'r') as pf:
                    for line in pf:
                        parts = line.split()
                        if len(parts) > 1:
                            recalled_items.add((f.replace('.par',''), int(parts[1])))
        
        # Get Presentations from .log files (ONLY task_id == -1)
        for f in os.listdir(sess_path):
            if f.endswith('.log'):
                with open(os.path.join(sess_path, f), 'r') as lf:
                    for line in lf:
                        p = line.split()
                        # Index 2: Event Type, Index 3: List, Index 5: WordID, Index 6: TaskID
                        if len(p) >= 7 and p[2] == 'FR_PRES' and p[6] == '-1':
                            total_pres_no_task += 1
                            if (p[3], int(p[5])) in recalled_items:
                                total_rec_no_task += 1
                                
    if total_pres_no_task > 0:
        results.append({
            'folder_id': folder_id,
            'No_Task_Recall_Score': total_rec_no_task / total_pres_no_task,
            'Total_No_Task_Presentations': total_pres_no_task
        })

# ==========================================
# 4. MERGE & SAVE
# ==========================================
df_results = pd.DataFrame(results)
# Merge back with demographics (age, sex)
df_final = pd.merge(df_results, df_young, on='folder_id')

# Keep only relevant columns
final_columns = ['participant_id', 'age', 'sex', 'No_Task_Recall_Score', 'Total_No_Task_Presentations']
df_final = df_final[final_columns]

df_final.to_csv(OUTPUT_FILE, index=False)

print("\n" + "="*30)
print(f"PROCESS COMPLETE")
print(f"File saved to: {OUTPUT_FILE}")
print(f"Participants included: {len(df_final)}")
print("="*30)