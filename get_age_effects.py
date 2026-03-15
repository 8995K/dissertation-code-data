import os
import pandas as pd
import scipy.stats as stats

# ==========================================
# 1. SET YOUR PATHS
# ==========================================
DATA_DIR = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\ltpFR" 
PARTICIPANTS_FILE = r"C:\Users\aalfi\Downloads\participants.txt"

# ==========================================
# 2. LOAD PARTICIPANTS & AGE
# ==========================================
print("🔄 Loading participants.txt...")
participants = pd.read_csv(PARTICIPANTS_FILE, sep='\t', na_values='n/a')
age_map = {row['participant_id'].replace('sub-', ''): row['age'] for _, row in participants.iterrows()}

# ==========================================
# 3. SCAN LOGS (PARTICIPANT-BY-PARTICIPANT)
# ==========================================
final_results = [] 

print(f"\n{'Subject':<10} | {'Age':<5} | {'Words':<6} | {'Recall %':<8}")
print("-" * 40)

for subj_folder in sorted(os.listdir(DATA_DIR)):
    # Match folder name to the age_map
    if subj_folder not in age_map:
        continue
    
    subj_path = os.path.join(DATA_DIR, subj_folder)
    if not os.path.isdir(subj_path): continue

    pres_count = 0
    rec_count = 0

    # Dig into session folders
    for sess in os.listdir(subj_path):
        sess_path = os.path.join(subj_path, sess)
        if not os.path.isdir(sess_path): continue
        
        log_files = [f for f in os.listdir(sess_path) if f.endswith('.log')]
        for log_f in log_files:
            log_full_path = os.path.join(sess_path, log_f)
            
            with open(log_full_path, 'r') as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 7 and parts[2] == 'FR_PRES':
                        list_num = parts[3]
                        word_id  = int(parts[5])
                        task_id  = parts[6]
                        
                        # Only baseline task words
                        if task_id == '-1':
                            pres_count += 1
                            
                            # Check recall in .par file
                            par_file = os.path.join(sess_path, f"{list_num}.par")
                            if os.path.exists(par_file):
                                with open(par_file, 'r') as pf:
                                    recalled_ids = [int(l.split()[1]) for l in pf if len(l.split()) > 1]
                                    if word_id in recalled_ids:
                                        rec_count += 1

    # Calculate for this specific participant
    if pres_count > 0:
        accuracy = rec_count / pres_count
        subj_age = age_map[subj_folder]
        
        # --- PROGRESS CHECK: Print result for THIS participant ---
        print(f"{subj_folder:<10} | {subj_age:<5.1f} | {pres_count:<6} | {accuracy*100:>7.1f}%")
        
        final_results.append({
            'Subject_ID': subj_folder,
            'Age': subj_age,
            'Recall_Accuracy': accuracy,
            'Total_Words': pres_count
        })

# ==========================================
# 4. FINAL STATISTICS
# ==========================================
df_final = pd.DataFrame(final_results).dropna()

if not df_final.empty:
    r, p = stats.pearsonr(df_final['Age'], df_final['Recall_Accuracy'])
    
    print("\n" + "="*45)
    print("📈 FINAL CORRELATION RESULTS")
    print("-" * 45)
    print(f"Total Participants Analyzed: {len(df_final)}")
    print(f"Pearson Correlation (r):      {r:.4f}")
    print(f"P-value:                     {p:.5f}")
    print("="*45)
    
    # Save a clean copy for your dissertation
    save_path = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\Age_Recall_Master_Table.csv"
    df_final.to_csv(save_path, index=False)
    print(f"\n✅ Data exported to: {save_path}")
else:
    print("\n[!] No data was successfully matched. Check Subject ID formats.")