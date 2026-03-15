import pandas as pd
from statsmodels.stats.proportion import proportions_chisquare

# 1. Load the trial-level data
# Ensure this path is correct for your computer
file_path = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\Analysis_Results\Trial_Level_Data_Full.csv"
df = pd.read_csv(file_path)

# 2. Basic Aggregation
# Task_ID mapping: -1 = No Task, 0 = Size, 1 = Animacy
summary = df.groupby('Task_ID')['Recalled'].agg(['count', 'sum']).reset_index()
summary.columns = ['Task_ID', 'Presentations', 'Recalled']
summary['Recall_Prob'] = summary['Recalled'] / summary['Presentations']

# Map names for readability
task_names = {-1: "No Task", 0: "Size", 1: "Animacy"}
summary['Task_Name'] = summary['Task_ID'].map(task_names)

# 3. Create the "Combined" (Size + Animacy) metrics
size_ani_df = df[df['Task_ID'].isin([0, 1])]
combined_pres = len(size_ani_df)
combined_rec = size_ani_df['Recalled'].sum()
combined_prob = combined_rec / combined_pres

# 4. Helper Function for Pairwise Significance
def get_p_value(count1, nob1, count2, nob2):
    stat, pval, table = proportions_chisquare([count1, count2], [nob1, nob2])
    return pval

# Extract specific values for the tests
no_task = summary[summary['Task_ID'] == -1].iloc[0]
size = summary[summary['Task_ID'] == 0].iloc[0]
animacy = summary[summary['Task_ID'] == 1].iloc[0]

# 5. Run the 4 requested tests
p_size_vs_ani = get_p_value(size['Recalled'], size['Presentations'], 
                            animacy['Recalled'], animacy['Presentations'])

p_size_vs_notask = get_p_value(size['Recalled'], size['Presentations'], 
                               no_task['Recalled'], no_task['Presentations'])

p_notask_vs_ani = get_p_value(no_task['Recalled'], no_task['Presentations'], 
                              animacy['Recalled'], animacy['Presentations'])

p_notask_vs_both = get_p_value(no_task['Recalled'], no_task['Presentations'], 
                               combined_rec, combined_pres)

# --- DISPLAY RESULTS ---
print("=== DESCRIPTIVE STATISTICS PER TASK ===")
print(summary[['Task_Name', 'Presentations', 'Recalled', 'Recall_Prob']].to_string(index=False))

print(f"\nCombined (Size & Animacy): {combined_rec} recalled / {combined_pres} presented (Prob: {combined_prob:.4f})")

print("\n=== SIGNIFICANCE TESTS (Pairwise) ===")
print(f"1. Size vs. Animacy:             p = {p_size_vs_ani:.4e}")
print(f"2. Size vs. No Task:             p = {p_size_vs_notask:.4e}")
print(f"3. No Task vs. Animacy:          p = {p_notask_vs_ani:.4e}")
print(f"4. No Task vs. Combined (S & A): p = {p_notask_vs_both:.4e}")