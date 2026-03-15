import pandas as pd
import numpy as np
from scipy.stats import pearsonr
import os
import sys

# ==========================================
# 1. SETUP PATH & LOAD DATA
# ==========================================
FILE_PATH = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\Analysis_Results\Final_Model_Data.csv"

def spearman_brown(r):
    """Applies the Spearman-Brown Prophecy formula."""
    return (2 * r) / (1 + r) if (1 + r) != 0 else 0

# Load the data
print("🔄 Loading Final_Model_Data.csv...")
df_full = pd.read_csv(FILE_PATH)

# Define conditions
tasks = [-1, 0, 1]  # -1: No Task, 0: Size, 1: Animacy
task_map = {-1: "No Task", 0: "Size Task", 1: "Animacy Task"}
groups = ['M', 'F', 'All']

all_iteration_results = []

print(f"\n🚀 Starting IRR Analysis: 9 conditions x 5 iterations = 45 total runs")
print("-" * 70)

# ==========================================
# 2. MAIN NESTED LOOPS
# ==========================================
for task_id in tasks:
    task_name = task_map[task_id]
    # Filter by task first
    df_task = df_full[df_full['Task_ID'] == task_id].copy()
    
    for group in groups:
        # Filter by sex
        if group == 'All':
            df_sub = df_task.copy()
        else:
            # Use df_task here to avoid the Reindexing Warning
            df_sub = df_task[df_task['Sex'] == group].copy()
        
        unique_subs = list(df_sub['Subject_ID'].unique())
        n_subs = len(unique_subs)
        
        if n_subs < 2:
            print(f"⚠️ Skipping {task_name} | Group: {group} (Not enough subjects: {n_subs})")
            continue
            
        iteration_rhos = []
        
        for i in range(1, 6):
            # --- Progress Checker ---
            sys.stdout.write(f"\r🏃 Processing: {task_name} | Group: {group} | Iteration: {i}/5...    ")
            sys.stdout.flush()

            # 1. Shuffle subjects (using a list to avoid the StringArray warning)
            np.random.shuffle(unique_subs)
            
            # 2. Split
            half = n_subs // 2
            subs1 = unique_subs[:half]
            subs2 = unique_subs[half:]
            
            # 3. Get mean recall per word for each half
            h1_means = df_sub[df_sub['Subject_ID'].isin(subs1)].groupby('Word_ID')['Recalled'].mean()
            h2_means = df_sub[df_sub['Subject_ID'].isin(subs2)].groupby('Word_ID')['Recalled'].mean()
            
            # 4. Align words
            combined = pd.concat([h1_means, h2_means], axis=1, join='inner')
            combined.columns = ['h1', 'h2']
            
            if len(combined) > 2:
                r, _ = pearsonr(combined['h1'], combined['h2'])
                rho = spearman_brown(r)
                iteration_rhos.append(rho)
        
        # Calculate mean for this specific condition
        condition_mean = np.mean(iteration_rhos) if iteration_rhos else np.nan
        
        all_iteration_results.append({
            'Task': task_name,
            'Group': group,
            'Mean_IRR': condition_mean,
            'Subjects_N': n_subs
        })
        print(f"Done. Mean IRR: {condition_mean:.4f}")

# ==========================================
# 3. SUMMARY TABLE
# ==========================================
res_df = pd.DataFrame(all_iteration_results)
summary = res_df.pivot(index='Task', columns='Group', values='Mean_IRR')

print("\n" + "="*50)
print("FINAL SPLIT-HALF RELIABILITY SUMMARY")
print("="*50)
print(summary)
print("="*50)

# Save
output_path = os.path.join(os.path.dirname(FILE_PATH), "IRR_by_Task_Results.csv")
res_df.to_csv(output_path, index=False)
print(f"\n✅ Detailed results saved to: {output_path}")