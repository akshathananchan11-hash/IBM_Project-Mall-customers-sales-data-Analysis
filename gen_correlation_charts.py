"""
Generate correlation charts for the Data Correlation section.
Charts:
  1. Annotated correlation heatmap (Pearson)
  2. Full scatter matrix (all numeric pairs) with regression lines
  3. Age vs Income scatter + regression
  4. Age vs Score scatter + regression
  5. Income vs Score scatter + regression
  6. Gender-split scatter: Income vs Score
  7. Bar chart of absolute correlation coefficients

All saved to ./output/
"""

import os, json, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import LinearSegmentedColormap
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
    "grid.alpha"       : 0.25,
    "figure.dpi"       : 150,
})

NUM_COLS  = ["Age", "Income", "Score"]
COL_NAMES = {"Age": "Age", "Income": "Annual Income (k$)", "Score": "Spending Score"}
COLORS    = {"Age": "#3b82d4", "Income": "#e05252", "Score": "#f59e0b"}
FEMALE_C  = "#e05252"
MALE_C    = "#3b82d4"

# ── 1. Correlation Heatmap ────────────────────────────────────────────────────
corr = df[NUM_COLS].corr()

fig, ax = plt.subplots(figsize=(6, 5))

# custom diverging colormap: red → white → blue
cmap = LinearSegmentedColormap.from_list(
    "rw_b", ["#e05252", "#ffffff", "#3b82d4"], N=256)

im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1, aspect="auto")
plt.colorbar(im, ax=ax, shrink=0.8, label="Pearson r")

labels = ["Age", "Annual Income\n(k$)", "Spending\nScore"]
ax.set_xticks(range(3)); ax.set_xticklabels(labels, fontsize=11)
ax.set_yticks(range(3)); ax.set_yticklabels(labels, fontsize=11)
ax.grid(False)

# annotate cells
for i in range(3):
    for j in range(3):
        v = corr.values[i, j]
        txt_color = "white" if abs(v) > 0.6 else "#1f2328"
        ax.text(j, i, f"{v:.3f}", ha="center", va="center",
                fontsize=13, fontweight="bold", color=txt_color)

ax.set_title("Pearson Correlation Heatmap", fontsize=14, fontweight="bold", pad=12)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_heatmap.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_heatmap.png")

# ── 2. Full Scatter Matrix ────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 3, figsize=(11, 10))
fig.suptitle("Scatter Matrix — All Numeric Pairs", fontsize=14, fontweight="bold", y=1.01)

for i, col_y in enumerate(NUM_COLS):
    for j, col_x in enumerate(NUM_COLS):
        ax = axes[i][j]
        if i == j:
            # Diagonal: histogram
            ax.hist(df[col_y], bins=15, color=COLORS[col_y],
                    edgecolor="white", linewidth=0.5, alpha=0.8)
            ax.set_title(COL_NAMES[col_y], fontsize=10, fontweight="bold",
                         color=COLORS[col_y])
            ax.grid(True, alpha=0.25)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
        else:
            # Off-diagonal: scatter + regression
            x = df[col_x].values
            y = df[col_y].values
            slope, intercept, r, p, se = scipy_stats.linregress(x, y)
            xr = np.linspace(x.min(), x.max(), 100)
            yr = slope * xr + intercept

            ax.scatter(x, y, alpha=0.4, s=20,
                       color=COLORS[col_x], edgecolors="none")
            ax.plot(xr, yr, color="#1f2328", linewidth=1.5, linestyle="--")
            ax.set_title(f"r = {r:.3f}", fontsize=9,
                         color="#15803d" if abs(r) > 0.3 else "#57606a")
            ax.grid(True, alpha=0.25)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        if i == 2:
            ax.set_xlabel(COL_NAMES[col_x], fontsize=9)
        if j == 0:
            ax.set_ylabel(COL_NAMES[col_y], fontsize=9)

plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_scatter_matrix.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_scatter_matrix.png")

# ── Helper: single scatter with regression ────────────────────────────────────
def scatter_reg(ax, x_col, y_col, color, title=None):
    x = df[x_col].values
    y = df[y_col].values
    slope, intercept, r, p_val, se = scipy_stats.linregress(x, y)
    xr = np.linspace(x.min(), x.max(), 200)
    yr = slope * xr + intercept

    ax.scatter(x, y, alpha=0.55, s=35, color=color, edgecolors="white", linewidths=0.4)
    ax.plot(xr, yr, color="#1f2328", linewidth=2, linestyle="--",
            label=f"y = {slope:.2f}x + {intercept:.1f}")

    # confidence band (95%)
    n = len(x)
    x_mean = x.mean()
    sx = ((xr - x_mean) ** 2).sum() ** 0.5
    t_crit = scipy_stats.t.ppf(0.975, df=n - 2)
    mse = np.sqrt(((y - (slope * x + intercept)) ** 2).sum() / (n - 2))
    band = t_crit * mse * np.sqrt(1/n + (xr - x_mean)**2 / ((x - x_mean)**2).sum())
    ax.fill_between(xr, yr - band, yr + band, alpha=0.15, color="#1f2328")

    r2_txt = f"r = {r:.3f}   |   R² = {r**2:.3f}   |   p = {p_val:.3f}"
    ax.set_xlabel(COL_NAMES[x_col], fontsize=11)
    ax.set_ylabel(COL_NAMES[y_col], fontsize=11)
    t = title or f"{COL_NAMES[x_col]}  vs  {COL_NAMES[y_col]}"
    ax.set_title(t, fontsize=12, fontweight="bold")
    ax.legend(fontsize=9, framealpha=0.6)

    # annotation box
    strength = "Strong" if abs(r) > 0.6 else ("Moderate" if abs(r) > 0.3 else "Weak")
    direction = "positive" if r > 0 else "negative"
    note = f"{strength} {direction}  |  {r2_txt}"
    ax.text(0.03, 0.96, note, transform=ax.transAxes,
            fontsize=8, va="top", color="#57606a",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#f7f8fa",
                      edgecolor="#e5e7eb", alpha=0.9))
    return r, p_val

# ── 3. Age vs Income ─────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
scatter_reg(ax, "Age", "Income", COLORS["Age"])
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_age_income.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_age_income.png")

# ── 4. Age vs Score ───────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
scatter_reg(ax, "Age", "Score", COLORS["Score"])
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_age_score.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_age_score.png")

# ── 5. Income vs Score ────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
scatter_reg(ax, "Income", "Score", COLORS["Income"])
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_income_score.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_income_score.png")

# ── 6. Gender-split: Income vs Score ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
fig.suptitle("Income vs Spending Score — Split by Gender", fontsize=13, fontweight="bold")

for ax, (gender, gcolor) in zip(axes, [("Female", FEMALE_C), ("Male", MALE_C)]):
    sub = df[df["Gender"] == gender]
    x = sub["Income"].values; y = sub["Score"].values
    slope, intercept, r, p_val, _ = scipy_stats.linregress(x, y)
    xr = np.linspace(x.min(), x.max(), 200)
    ax.scatter(x, y, alpha=0.6, s=35, color=gcolor, edgecolors="white", linewidths=0.4,
               label=f"n={len(sub)}")
    ax.plot(xr, slope * xr + intercept, color="#1f2328", linewidth=2, linestyle="--",
            label=f"r={r:.3f}")
    ax.set_title(f"{gender}  (r = {r:.3f})", fontsize=12, fontweight="bold", color=gcolor)
    ax.set_xlabel("Annual Income (k$)", fontsize=11)
    ax.set_ylabel("Spending Score", fontsize=11)
    ax.legend(fontsize=10, framealpha=0.6)

plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_gender_split.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_gender_split.png")

# ── 7. Bar chart: absolute correlation coefficients ───────────────────────────
pairs = [
    ("Age",    "Income", "Age vs Income"),
    ("Age",    "Score",  "Age vs Score"),
    ("Income", "Score",  "Income vs Score"),
]
abs_rs = []
for c1, c2, lbl in pairs:
    r = df[c1].corr(df[c2])
    abs_rs.append((lbl, r, abs(r)))

fig, ax = plt.subplots(figsize=(7, 4))
lbls = [a[0] for a in abs_rs]
vals = [a[1] for a in abs_rs]   # keep sign
bar_colors = ["#f59e0b" if abs(v) > 0.3 else "#cbd5e1" for v in vals]

bars = ax.barh(lbls, vals, color=bar_colors, edgecolor="white", height=0.5)
ax.axvline(0, color="#1f2328", linewidth=1)
ax.axvline(0.3,  color="#10b981", linewidth=1, linestyle="--", alpha=0.6)
ax.axvline(-0.3, color="#10b981", linewidth=1, linestyle="--", alpha=0.6)
ax.axvline(0.6,  color="#e05252", linewidth=1, linestyle="--", alpha=0.6)
ax.axvline(-0.6, color="#e05252", linewidth=1, linestyle="--", alpha=0.6)
for bar, v in zip(bars, vals):
    ax.text(v + (0.01 if v >= 0 else -0.01), bar.get_y() + bar.get_height()/2,
            f"r = {v:.3f}", va="center", ha="left" if v >= 0 else "right",
            fontsize=11, fontweight="bold", color="#1f2328")
ax.set_xlim(-1, 1)
ax.set_xlabel("Pearson r", fontsize=11)
ax.set_title("Pairwise Correlation Coefficients", fontsize=13, fontweight="bold")
ax.text(0.32, -0.18, "moderate", fontsize=8, color="#10b981", transform=ax.get_xaxis_transform())
ax.text(0.62, -0.18, "strong",   fontsize=8, color="#e05252", transform=ax.get_xaxis_transform())
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_bar.png"), bbox_inches="tight")
plt.close()
print("  Saved → corr_bar.png")

# ── Save correlation stats JSON ───────────────────────────────────────────────
corr_stats = {}
for c1, c2, lbl in pairs:
    x = df[c1].values; y = df[c2].values
    slope, intercept, r, p_val, se = scipy_stats.linregress(x, y)
    strength = "Strong" if abs(r) > 0.6 else ("Moderate" if abs(r) > 0.3 else "Weak / None")
    direction = "positive" if r > 0 else "negative"
    corr_stats[lbl] = {
        "r": round(r, 4), "r2": round(r**2, 4),
        "p_val": round(p_val, 4), "slope": round(slope, 4),
        "intercept": round(intercept, 4),
        "strength": strength, "direction": direction,
        "significant": bool(p_val < 0.05)
    }

with open(os.path.join(OUT, "corr_stats.json"), "w") as f:
    json.dump(corr_stats, f, indent=2)
print("  Saved → corr_stats.json")
print("\n✅  Correlation charts complete.")
