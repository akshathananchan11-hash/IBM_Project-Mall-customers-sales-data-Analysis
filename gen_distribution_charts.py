"""
Generate per-column distribution charts for the Data Distribution section.
Outputs one combined figure per column: histogram + box plot side by side.
Also outputs a gender bar chart.
All saved to ./output/
"""

import os, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats as scipy_stats

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
CSV  = os.path.join(BASE, "Mall_Customers.csv")
OUT  = os.path.join(BASE, "output")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(CSV)
df.columns = ["CustomerID", "Gender", "Age", "Income", "Score"]

plt.rcParams.update({
    "font.family"      : "DejaVu Sans",
    "axes.spines.top"  : False,
    "axes.spines.right": False,
    "axes.grid"        : True,
    "grid.alpha"       : 0.3,
    "figure.dpi"       : 150,
})

# ── colour palette ────────────────────────────────────────────────────────────
COL_AGE    = "#3b82d4"
COL_INCOME = "#e05252"
COL_SCORE  = "#f59e0b"
COL_GENDER = ["#e05252", "#3b82d4"]   # Female, Male

# ── helper: descriptive annotation ───────────────────────────────────────────
def annotate_stats(ax, series, color):
    mn  = series.mean()
    med = series.median()
    ax.axvline(mn,  color=color,   linewidth=1.8, linestyle="--",  label=f"Mean {mn:.1f}")
    ax.axvline(med, color="#1f2328", linewidth=1.8, linestyle=":",  label=f"Median {med:.1f}")
    ax.legend(fontsize=9, framealpha=.6)

def dist_label(series):
    """Return a short distribution description based on skewness."""
    sk = series.skew()
    ku = series.kurtosis()
    if abs(sk) < 0.3:
        shape = "Approximately Symmetric"
    elif sk > 0:
        shape = "Right-skewed (positive)"
    else:
        shape = "Left-skewed (negative)"
    return shape, sk, ku

# ── 1. AGE ────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(11, 4.5))
gs  = gridspec.GridSpec(1, 2, figure=fig, wspace=0.35)

ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])

# histogram
ax1.hist(df["Age"], bins=18, color=COL_AGE, edgecolor="white", linewidth=0.7, alpha=0.85)
annotate_stats(ax1, df["Age"], "#c084fc")
ax1.set_xlabel("Age (years)", fontsize=11)
ax1.set_ylabel("Frequency", fontsize=11)
ax1.set_title("Age — Histogram", fontsize=13, fontweight="bold")

# box plot
bp = ax2.boxplot(df["Age"], vert=True, patch_artist=True,
                 medianprops=dict(color="#1f2328", linewidth=2),
                 whiskerprops=dict(linewidth=1.4),
                 capprops=dict(linewidth=1.4),
                 flierprops=dict(marker="o", markersize=5,
                                 markerfacecolor=COL_AGE, markeredgewidth=0.5))
bp["boxes"][0].set_facecolor(COL_AGE); bp["boxes"][0].set_alpha(0.6)
ax2.set_xticks([])
ax2.set_ylabel("Age (years)", fontsize=11)
ax2.set_title("Age — Box Plot", fontsize=13, fontweight="bold")

shape, sk, ku = dist_label(df["Age"])
fig.suptitle(f"Age Distribution  ·  {shape}  (skew={sk:.2f}, kurtosis={ku:.2f})",
             fontsize=12, color="#57606a", y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "dist_age.png"), bbox_inches="tight")
plt.close()
print("  Saved → dist_age.png")

# ── 2. INCOME ─────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(11, 4.5))
gs  = gridspec.GridSpec(1, 2, figure=fig, wspace=0.35)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])

ax1.hist(df["Income"], bins=18, color=COL_INCOME, edgecolor="white", linewidth=0.7, alpha=0.85)
annotate_stats(ax1, df["Income"], "#c084fc")
ax1.set_xlabel("Annual Income (k$)", fontsize=11)
ax1.set_ylabel("Frequency", fontsize=11)
ax1.set_title("Income — Histogram", fontsize=13, fontweight="bold")

bp = ax2.boxplot(df["Income"], vert=True, patch_artist=True,
                 medianprops=dict(color="#1f2328", linewidth=2),
                 whiskerprops=dict(linewidth=1.4),
                 capprops=dict(linewidth=1.4),
                 flierprops=dict(marker="o", markersize=5,
                                 markerfacecolor=COL_INCOME, markeredgewidth=0.5))
bp["boxes"][0].set_facecolor(COL_INCOME); bp["boxes"][0].set_alpha(0.6)
ax2.set_xticks([])
ax2.set_ylabel("Annual Income (k$)", fontsize=11)
ax2.set_title("Income — Box Plot", fontsize=13, fontweight="bold")

shape, sk, ku = dist_label(df["Income"])
fig.suptitle(f"Income Distribution  ·  {shape}  (skew={sk:.2f}, kurtosis={ku:.2f})",
             fontsize=12, color="#57606a", y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "dist_income.png"), bbox_inches="tight")
plt.close()
print("  Saved → dist_income.png")

# ── 3. SPENDING SCORE ─────────────────────────────────────────────────────────
fig = plt.figure(figsize=(11, 4.5))
gs  = gridspec.GridSpec(1, 2, figure=fig, wspace=0.35)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])

ax1.hist(df["Score"], bins=18, color=COL_SCORE, edgecolor="white", linewidth=0.7, alpha=0.85)
annotate_stats(ax1, df["Score"], "#c084fc")
ax1.set_xlabel("Spending Score (1–100)", fontsize=11)
ax1.set_ylabel("Frequency", fontsize=11)
ax1.set_title("Spending Score — Histogram", fontsize=13, fontweight="bold")

bp = ax2.boxplot(df["Score"], vert=True, patch_artist=True,
                 medianprops=dict(color="#1f2328", linewidth=2),
                 whiskerprops=dict(linewidth=1.4),
                 capprops=dict(linewidth=1.4),
                 flierprops=dict(marker="o", markersize=5,
                                 markerfacecolor=COL_SCORE, markeredgewidth=0.5))
bp["boxes"][0].set_facecolor(COL_SCORE); bp["boxes"][0].set_alpha(0.6)
ax2.set_xticks([])
ax2.set_ylabel("Spending Score", fontsize=11)
ax2.set_title("Spending Score — Box Plot", fontsize=13, fontweight="bold")

shape, sk, ku = dist_label(df["Score"])
fig.suptitle(f"Spending Score Distribution  ·  {shape}  (skew={sk:.2f}, kurtosis={ku:.2f})",
             fontsize=12, color="#57606a", y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "dist_score.png"), bbox_inches="tight")
plt.close()
print("  Saved → dist_score.png")

# ── 4. GENDER (bar + pie stacked) ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
gc = df["Gender"].value_counts()

# bar
axes[0].bar(gc.index, gc.values, color=COL_GENDER, edgecolor="white", linewidth=1)
for i, (lbl, v) in enumerate(gc.items()):
    axes[0].text(i, v + 1.5, str(v), ha="center", fontsize=12, fontweight="bold", color="#1f2328")
axes[0].set_ylabel("Count", fontsize=11)
axes[0].set_title("Gender — Bar Chart", fontsize=13, fontweight="bold")
axes[0].set_ylim(0, gc.max() * 1.15)

# pie
wedges, texts, autotexts = axes[1].pie(
    gc.values, labels=gc.index,
    colors=COL_GENDER, startangle=140,
    autopct="%1.1f%%",
    wedgeprops=dict(edgecolor="white", linewidth=2),
    textprops=dict(fontsize=12))
for at in autotexts:
    at.set_fontsize(11); at.set_fontweight("bold")
axes[1].set_title("Gender — Proportion", fontsize=13, fontweight="bold")

plt.suptitle("Gender Distribution  ·  Categorical (Binary)", fontsize=12, color="#57606a")
plt.tight_layout()
fig.savefig(os.path.join(OUT, "dist_gender.png"), bbox_inches="tight")
plt.close()
print("  Saved → dist_gender.png")

# ── 5. ALL-IN-ONE overview: 3 overlaid box plots ─────────────────────────────
fig, ax = plt.subplots(figsize=(9, 4.5))
# normalise to 0-1 for overlay
def norm(s): return (s - s.min()) / (s.max() - s.min())

data_norm = [norm(df["Age"]).values, norm(df["Income"]).values, norm(df["Score"]).values]
bp = ax.boxplot(data_norm, patch_artist=True, vert=True,
                medianprops=dict(color="#1f2328", linewidth=2.5),
                whiskerprops=dict(linewidth=1.5),
                capprops=dict(linewidth=1.5),
                flierprops=dict(marker="o", markersize=4, markeredgewidth=0.5))

colors = [COL_AGE, COL_INCOME, COL_SCORE]
for patch, c in zip(bp["boxes"], colors):
    patch.set_facecolor(c); patch.set_alpha(0.65)

ax.set_xticks([1, 2, 3])
ax.set_xticklabels(["Age", "Annual Income (k$)", "Spending Score"], fontsize=12)
ax.set_ylabel("Normalised value (0–1)", fontsize=11)
ax.set_title("Side-by-Side Box Plots — All Numeric Columns (Normalised)", fontsize=13, fontweight="bold")
plt.tight_layout()
fig.savefig(os.path.join(OUT, "dist_allbox.png"), bbox_inches="tight")
plt.close()
print("  Saved → dist_allbox.png")

# ── Compute stats for the section ────────────────────────────────────────────
import json

dist_stats = {}
for col, label in [("Age","Age"), ("Income","Income"), ("Score","Score")]:
    s = df[col]
    shape, sk, ku = dist_label(s)
    Q1 = s.quantile(0.25); Q3 = s.quantile(0.75); IQR = Q3 - Q1
    outliers = int(((s < Q1 - 1.5*IQR) | (s > Q3 + 1.5*IQR)).sum())
    dist_stats[col] = {
        "mean": round(float(s.mean()),2),
        "median": round(float(s.median()),2),
        "std": round(float(s.std()),2),
        "min": int(s.min()), "max": int(s.max()),
        "Q1": float(Q1), "Q3": float(Q3), "IQR": round(float(IQR),2),
        "skew": round(float(sk),3), "kurtosis": round(float(ku),3),
        "outliers": outliers, "shape": shape,
    }

with open(os.path.join(OUT, "dist_stats.json"), "w") as f:
    json.dump(dist_stats, f, indent=2)
print("  Saved → dist_stats.json")
print("\n✅  Distribution charts complete.")
