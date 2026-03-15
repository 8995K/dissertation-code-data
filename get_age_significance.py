import pandas as pd
import scipy.stats as stats

# 1. LOAD DATA
DATA_PATH = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\Age_Recall_Master_Table.csv"
df = pd.read_csv(DATA_PATH)

# 2. DEFINE GROUPS
# Standard threshold: Young < 30, Old >= 60
young_group = df[df['Age'] < 30]['Recall_Accuracy']
old_group = df[df['Age'] >= 60]['Recall_Accuracy']

# 3. CALCULATE DESCRIPTIVES
mean_young = young_group.mean()
mean_old = old_group.mean()
exact_diff = mean_young - mean_old

# 4. STATISTICAL TEST (t-test)
# We use Welch's t-test (equal_var=False) as it's more robust
t_stat, p_val = stats.ttest_ind(young_group, old_group, equal_var=False)

# 5. OUTPUT RESULTS
print("="*45)
print("GROUP COMPARISON: YOUNG VS. OLD RECALL")
print("-" * 45)
print(f"Young Adults (N={len(young_group)}): Mean = {mean_young*100:.2f}%")
print(f"Older Adults (N={len(old_group)}): Mean = {mean_old*100:.2f}%")
print("-" * 45)
print(f"Exact Difference: {exact_diff*100:.2f} percentage points")
print(f"t-statistic:      {t_stat:.4f}")
print(f"p-value:          {p_val:.5e}") # Scientific notation for small p-values
print("="*45)

if p_val < 0.05:
    print("✨ SUCCESS: The difference is statistically significant.")
else:
    print("⚪ The difference is not statistically significant.")