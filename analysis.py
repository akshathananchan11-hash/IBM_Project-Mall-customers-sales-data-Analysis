"""
Mall Customers – Full Data Analysis
Outputs: JSON stats file + PNG charts, all saved to ./output/
"""

import os, json, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
CSV    = os.path.join(BASE, "Mall_Customers.csv")
OUT    = os.path.join(BASE, "output")
os.makedirs(OUT, exist_ok=True)

PALETTE = ["#3b82d4", "#e05252", "#f59e0b", "#10b981", "#7c5cd8", "#f97316"]
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.dpi": 150,
})

# ── 1. Load & Clean ──────────────────────────────────────────────────────────
df = pd.read_csv(CSV)
df.columns = ["CustomerID", "Gender", "Age", "Income", "Score"]

before_rows  = len(df)
df.drop_duplicates(inplace=True)
df.dropna(inplace=True)
after_rows   = len(df)
dropped_rows = before_rows - after_rows

# ── 2. Descriptive Statistics ────────────────────────────────────────────────
num_cols = ["Age", "Income", "Score"]
desc = df[num_cols].describe().round(2)

stats = {}
for col in num_cols:
    stats[col] = {
        "mean":   round(df[col].mean(), 2),
        "median": round(df[col].median(), 2),
        "std":    round(df[col].std(), 2),
        "min":    int(df[col].min()),
        "max":    int(df[col].max()),
        "q25":    round(df[col].quantile(0.25), 2),
        "q75":    round(df[col].quantile(0.75), 2),
    }

gender_counts = df["Gender"].value_counts().to_dict()
gender_pct    = (df["Gender"].value_counts(normalize=True)*100).round(1).to_dict()

# Age groups
bins   = [0, 20, 30, 40, 50, 60, 100]
labels = ["<20", "20-29", "30-39", "40-49", "50-59", "60+"]
df["AgeGroup"] = pd.cut(df["Age"], bins=bins, labels=labels, right=False)

age_group_counts = df["AgeGroup"].value_counts().sort_index().to_dict()
age_group_counts = {str(k): int(v) for k, v in age_group_counts.items()}

# Income brackets
df["IncomeBracket"] = pd.cut(df["Income"],
    bins=[0,30,60,90,120,200],
    labels=["Low\n(<30k)", "Lower-Mid\n(30-60k)", "Upper-Mid\n(60-90k)", "High\n(90-120k)", "Very High\n(>120k)"],
    right=False)

# Score tiers
df["ScoreTier"] = pd.cut(df["Score"],
    bins=[0, 33, 66, 101],
    labels=["Low\n(1-33)", "Mid\n(34-66)", "High\n(67-100)"],
    right=False)

# Gender vs avg score/income
gender_stats = df.groupby("Gender")[["Income","Score"]].mean().round(2).to_dict()

# Correlations
corr = df[num_cols].corr().round(3).to_dict()

# ── 3. KMeans Clustering (Income vs Score) ───────────────────────────────────
X = df[["Income", "Score"]].values
scaler = StandardScaler()
Xs = scaler.fit_transform(X)

inertias = []
K_range = range(2, 9)
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(Xs)
    inertias.append(km.inertia_)

best_k = 5          # elbow is visually at k=5 for this dataset
km_final = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df["Cluster"] = km_final.fit_predict(Xs)

cluster_labels = {
    0: "Cluster A", 1: "Cluster B", 2: "Cluster C",
    3: "Cluster D", 4: "Cluster E",
}
df["ClusterName"] = df["Cluster"].map(cluster_labels)
cluster_summary = df.groupby("ClusterName")[["Age","Income","Score"]].mean().round(1).to_dict()

# ── 4. Charts ────────────────────────────────────────────────────────────────

def savefig(name):
    plt.tight_layout()
    path = os.path.join(OUT, name)
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  Saved → {path}")

# 4-a Gender Pie
fig, ax = plt.subplots(figsize=(5, 5))
ax.pie(
    list(gender_counts.values()),
    labels=[f"{g}\n{gender_pct[g]}%" for g in gender_counts],
    colors=PALETTE[:2],
    startangle=140,
    wedgeprops={"edgecolor":"white","linewidth":2},
    textprops={"fontsize":13},
)
ax.set_title("Gender Distribution", fontsize=15, fontweight="bold", pad=14)
savefig("chart_gender_pie.png")

# 4-b Age Group Bar
fig, ax = plt.subplots(figsize=(7, 4))
ag_keys = list(age_group_counts.keys())
ag_vals = list(age_group_counts.values())
bars = ax.bar(ag_keys, ag_vals, color=PALETTE[0], edgecolor="white", linewidth=1.2)
ax.bar_label(bars, padding=3, fontsize=10)
ax.set_xlabel("Age Group", fontsize=12)
ax.set_ylabel("Number of Customers", fontsize=12)
ax.set_title("Customer Count by Age Group", fontsize=14, fontweight="bold")
savefig("chart_age_group.png")

# 4-c Income Distribution Histogram
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(df["Income"], bins=20, color=PALETTE[1], edgecolor="white", linewidth=0.8)
ax.axvline(stats["Income"]["mean"],   color="#1f2328", linewidth=1.5, linestyle="--", label=f'Mean: {stats["Income"]["mean"]}k')
ax.axvline(stats["Income"]["median"], color="#7c5cd8", linewidth=1.5, linestyle=":",  label=f'Median: {stats["Income"]["median"]}k')
ax.set_xlabel("Annual Income (k$)", fontsize=12)
ax.set_ylabel("Frequency", fontsize=12)
ax.set_title("Annual Income Distribution", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
savefig("chart_income_hist.png")

# 4-d Spending Score Distribution Histogram
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(df["Score"], bins=20, color=PALETTE[2], edgecolor="white", linewidth=0.8)
ax.axvline(stats["Score"]["mean"],   color="#1f2328", linewidth=1.5, linestyle="--", label=f'Mean: {stats["Score"]["mean"]}')
ax.axvline(stats["Score"]["median"], color="#7c5cd8", linewidth=1.5, linestyle=":",  label=f'Median: {stats["Score"]["median"]}')
ax.set_xlabel("Spending Score (1-100)", fontsize=12)
ax.set_ylabel("Frequency", fontsize=12)
ax.set_title("Spending Score Distribution", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
savefig("chart_score_hist.png")

# 4-e Income vs Score Scatter (coloured by Gender)
fig, ax = plt.subplots(figsize=(7, 5))
for g, col in zip(["Male","Female"], PALETTE[:2]):
    sub = df[df["Gender"]==g]
    ax.scatter(sub["Income"], sub["Score"], c=col, label=g, alpha=0.7, s=50, edgecolors="white", linewidths=0.5)
ax.set_xlabel("Annual Income (k$)", fontsize=12)
ax.set_ylabel("Spending Score (1-100)", fontsize=12)
ax.set_title("Income vs Spending Score by Gender", fontsize=14, fontweight="bold")
ax.legend(fontsize=11)
savefig("chart_income_vs_score_gender.png")

# 4-f KMeans Clusters scatter
fig, ax = plt.subplots(figsize=(7, 5))
for i, cname in cluster_labels.items():
    sub = df[df["Cluster"]==i]
    ax.scatter(sub["Income"], sub["Score"], c=PALETTE[i], label=cname, alpha=0.75, s=55, edgecolors="white", linewidths=0.5)
centers_orig = scaler.inverse_transform(km_final.cluster_centers_)
ax.scatter(centers_orig[:,0], centers_orig[:,1], c="black", marker="X", s=130, zorder=5, label="Centroids")
ax.set_xlabel("Annual Income (k$)", fontsize=12)
ax.set_ylabel("Spending Score (1-100)", fontsize=12)
ax.set_title("Customer Segments (K-Means, k=5)", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
savefig("chart_kmeans_clusters.png")

# 4-g Elbow curve
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(list(K_range), inertias, marker="o", color=PALETTE[4], linewidth=2, markersize=7)
ax.axvline(best_k, color="#e05252", linestyle="--", linewidth=1.2, label=f"Chosen k={best_k}")
ax.set_xlabel("Number of Clusters (k)", fontsize=12)
ax.set_ylabel("Inertia", fontsize=12)
ax.set_title("Elbow Method – Optimal k", fontsize=14, fontweight="bold")
ax.legend(fontsize=10)
savefig("chart_elbow.png")

# 4-h Gender vs Avg Income & Score (grouped bar)
fig, ax = plt.subplots(figsize=(6, 4))
genders = list(gender_stats["Income"].keys())
inc_vals   = [gender_stats["Income"][g]   for g in genders]
score_vals = [gender_stats["Score"][g]    for g in genders]
x = np.arange(len(genders))
w = 0.35
b1 = ax.bar(x - w/2, inc_vals,   w, label="Avg Income (k$)", color=PALETTE[0], edgecolor="white")
b2 = ax.bar(x + w/2, score_vals, w, label="Avg Score",        color=PALETTE[2], edgecolor="white")
ax.bar_label(b1, fmt="%.1f", padding=3, fontsize=9)
ax.bar_label(b2, fmt="%.1f", padding=3, fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(genders, fontsize=12)
ax.set_title("Gender – Avg Income vs Avg Spending Score", fontsize=13, fontweight="bold")
ax.legend(fontsize=10)
savefig("chart_gender_avg.png")

# 4-i Score by Age Group box plot
fig, ax = plt.subplots(figsize=(8, 4))
groups = [df[df["AgeGroup"]==g]["Score"].values for g in labels]
bp = ax.boxplot(groups, patch_artist=True, medianprops={"color":"black","linewidth":2})
for patch, col in zip(bp["boxes"], PALETTE):
    patch.set_facecolor(col)
    patch.set_alpha(0.75)
ax.set_xticklabels(labels, fontsize=11)
ax.set_xlabel("Age Group", fontsize=12)
ax.set_ylabel("Spending Score", fontsize=12)
ax.set_title("Spending Score Distribution by Age Group", fontsize=14, fontweight="bold")
savefig("chart_score_by_age_box.png")

# ── 5. Save JSON stats ────────────────────────────────────────────────────────
result = {
    "total_customers": int(len(df)),
    "dropped_rows": int(dropped_rows),
    "gender_counts": {k: int(v) for k,v in gender_counts.items()},
    "gender_pct": {k: float(v) for k,v in gender_pct.items()},
    "stats": stats,
    "age_group_counts": age_group_counts,
    "gender_stats": {
        "avg_income": {k: float(v) for k,v in gender_stats["Income"].items()},
        "avg_score":  {k: float(v) for k,v in gender_stats["Score"].items()},
    },
    "correlation": corr,
    "cluster_summary": {k: {col: float(v2) for col,v2 in v.items()} for k,v in cluster_summary.items()},
    "best_k": best_k,
}
json_path = os.path.join(OUT, "stats.json")
with open(json_path, "w") as f:
    json.dump(result, f, indent=2)
print(f"  Saved → {json_path}")

print("\n✅  Analysis complete. All files saved to ./output/")
