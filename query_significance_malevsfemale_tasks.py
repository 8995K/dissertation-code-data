import pandas as pd
import numpy as np
from scipy.stats import ttest_rel
from statsmodels.stats.multitest import multipletests

# ==========================================
# 1. LOAD DATA (YOUR 1,292-WORD SUBSET)
# ==========================================
data_path = r"C:\Users\aalfi\OneDrive\Documents\Dissertation\Analysis_Results\Final_Model_Data.csv"
df = pd.read_csv(data_path)

# Keep only valid trials
df = df.dropna(subset=["Sex", "Recalled", "Task_ID"])

# ==========================================
# 2. AGGREGATE TO WORD-LEVEL RECALL PROBABILITY
# ==========================================
word_level = (
    df
    .groupby(["Word_ID", "Word_String", "Task_ID", "Sex"])
    .agg(
        Recall_Prob=("Recalled", "mean"),
        N=("Recalled", "size")
    )
    .reset_index()
)

# Optional stability filter (recommended)
word_level = word_level[word_level["N"] >= 20]

# ==========================================
# 3. RUN PAIRED T-TESTS PER TASK
# ==========================================
results = []

for task in sorted(word_level["Task_ID"].unique()):
    task_df = word_level[word_level["Task_ID"] == task]

    # Pivot so each word has Male and Female recall
    pivot = task_df.pivot(
        index="Word_ID",
        columns="Sex",
        values="Recall_Prob"
    ).dropna()

    if pivot.shape[0] < 10:
        continue

    male = pivot["M"]
    female = pivot["F"]

    t, p = ttest_rel(male, female)
    diff = male - female
    d = diff.mean() / diff.std()

    results.append({
        "Task_ID": task,
        "Words": pivot.shape[0],
        "Male_Mean": male.mean(),
        "Female_Mean": female.mean(),
        "Mean_Diff": diff.mean(),
        "t": t,
        "p_raw": p,
        "Cohens_d": abs(d)
    })

results_df = pd.DataFrame(results)

# ==========================================
# 4. FDR CORRECTION ACROSS TASKS
# ==========================================
_, p_fdr, _, _ = multipletests(
    results_df["p_raw"],
    method="fdr_bh",
    alpha=0.05
)

results_df["p_FDR"] = p_fdr
results_df["Significant_FDR"] = results_df["p_FDR"] < 0.05

# ==========================================
# 5. FINAL REPORT
# ==========================================
print("\n" + "="*65)
print("SEX DIFFERENCES IN WORD MEMORABILITY (1,292-WORD SUBSET)")
print("FDR-CORRECTED P-VALUES")
print("="*65)

for _, r in results_df.iterrows():
    print("-" * 55)
    print(f"Task ID:            {r['Task_ID']}")
    print(f"Words Analyzed:     {int(r['Words'])}")
    print(f"Male Mean Recall:   {r['Male_Mean']:.4f}")
    print(f"Female Mean Recall: {r['Female_Mean']:.4f}")
    print(f"Mean Difference:    {r['Mean_Diff']:+.4f}")
    print(f"t-statistic:        {r['t']:.4f}")
    print(f"Raw p-value:        {r['p_raw']:.6g}")
    print(f"FDR p-value:        {r['p_FDR']:.6g}")
    print(f"Cohen's d:          {r['Cohens_d']:.4f}")
    print(f"RESULT:             {'SIGNIFICANT' if r['Significant_FDR'] else 'NOT SIGNIFICANT'}")
