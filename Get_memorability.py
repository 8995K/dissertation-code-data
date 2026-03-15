import os
import pandas as pd

# ==========================================
# 1. SET YOUR PATHS
# ==========================================
DATA_DIR = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\ltpFR" 
PARTICIPANTS_FILE = r"C:\Users\aalfi\Downloads\participants.txt"

# ==========================================
# 2. FILTER PARTICIPANTS
# ==========================================
participants = pd.read_csv(PARTICIPANTS_FILE, sep='\t', na_values='n/a')
# Keep young adults with sex data
young_adults = participants[participants['age'] < 30].dropna(subset=['sex'])
sex_map = {row['participant_id'].replace('sub-', ''): row['sex'] for _, row in young_adults.iterrows()}

# ==========================================
# 3. SCAN LOG FILES
# ==========================================
stats = {} 

print(f"Scanning data for {len(sex_map)} participants...")

for subj_folder in os.listdir(DATA_DIR):
    if subj_folder not in sex_map:
        continue
    
    current_sex = sex_map[subj_folder]
    subj_path = os.path.join(DATA_DIR, subj_folder)
    
    # Check session folders
    for sess in os.listdir(subj_path):
        sess_path = os.path.join(subj_path, sess)
        if not os.path.isdir(sess_path): continue
        
        log_files = [f for f in os.listdir(sess_path) if f.endswith('.log')]
        for log_f in log_files:
            log_full_path = os.path.join(sess_path, log_f)
            
            with open(log_full_path, 'r') as f:
                for line in f:
                    parts = line.split()
                    
                    # Based on your log:
                    # [2] is EVENT_TYPE (FR_PRES)
                    # [3] is List Number
                    # [4] is Word String
                    # [5] is Word ID
                    # [6] is Task ID
                    
                    if len(parts) >= 7 and parts[2] == 'FR_PRES':
                        list_num = parts[3]
                        word_str = parts[4]
                        word_id  = int(parts[5])
                        task_id  = parts[6]
                        
                        # In Madan's study, we only want "No Task" words.
                        # Looking at your log, Task '-1' seems to be the baseline/no-task control
                        if task_id == '-1':
                            if word_id not in stats:
                                stats[word_id] = {'Word': word_str, 'M_pres': 0, 'M_rec': 0, 'F_pres': 0, 'F_rec': 0}
                            
                            stats[word_id][f'{current_sex}_pres'] += 1
                            
                            # Check recall in .par file
                            par_file = os.path.join(sess_path, f"{list_num}.par")
                            if os.path.exists(par_file):
                                with open(par_file, 'r') as pf:
                                    # .par files usually: [timestamp] [wordID] [serialPos]
                                    recalled_ids = [int(l.split()[1]) for l in pf if len(l.split()) > 1]
                                    if word_id in recalled_ids:
                                        stats[word_id][f'{current_sex}_rec'] += 1

# ==========================================
# 4. FINAL OUTPUT (FORCE SAVE)
# ==========================================
if not stats:
    print("\n[!] No data was collected.")
else:
    final_list = []
    for w_id, data in stats.items():
        m_p = data['M_rec'] / data['M_pres'] if data['M_pres'] > 0 else 0
        f_p = data['F_rec'] / data['F_pres'] if data['F_pres'] > 0 else 0
        final_list.append({
            'WordID': w_id, 'Word': data['Word'],
            'Male_Memorability': m_p, 'Female_Memorability': f_p,
            'Male_N': data['M_pres'], 'Female_N': data['F_pres']
        })
    
    df = pd.DataFrame(final_list).sort_values('WordID')
    
    # 1. DEFINE A GUARANTEED PATH
    # Make sure this path exactly matches your existing Dissertation folder
    target_path = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\word_memorability_by_sex.csv"
    
    # 2. SAVE IT
    df.to_csv(target_path, index=False)
    
    # 3. VERIFY AND OPEN
    if os.path.exists(target_path):
        print("\n" + "="*30)
        print(f"SUCCESS! File found at:\n{target_path}")
        print("="*30)
        # This will attempt to open the folder window for you automatically
        os.startfile(os.path.dirname(target_path))
    else:
        print("\n[!] Error: Windows is not letting the file be written to that path.")