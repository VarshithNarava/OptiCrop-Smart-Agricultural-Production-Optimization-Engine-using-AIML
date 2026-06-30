"""Bivariate Analysis — Epic 2: Data Collection and Analysis
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import matplotlib.pyplot as plt
import seaborn as sns
from utils.data_loader import FEATURE_COLUMNS, load_dataset

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("Bivariate Analysis")
print("=" * 60)

df = load_dataset()
sns.set_theme(style="whitegrid")

# Pairwise scatter: N vs P colored by crop
fig, ax = plt.subplots(figsize=(10, 7))
sns.scatterplot(data=df, x="N", y="P", hue="label", alpha=0.7, ax=ax, legend=False)
ax.set_title("N vs P by Crop Type")
chart1 = OUTPUT_DIR / "bivariate_N_vs_P.png"
plt.savefig(chart1, dpi=120, bbox_inches="tight")
plt.close()

# Temperature vs Rainfall
fig, ax = plt.subplots(figsize=(10, 7))
sns.scatterplot(data=df, x="temperature", y="rainfall", hue="label", alpha=0.7, ax=ax, legend=False)
ax.set_title("Temperature vs Rainfall by Crop")
chart2 = OUTPUT_DIR / "bivariate_temp_vs_rainfall.png"
plt.savefig(chart2, dpi=120, bbox_inches="tight")
plt.close()

# Box plots per feature by crop (sample: top 5 crops)
top_crops = df["label"].value_counts().head(5).index
subset = df[df["label"].isin(top_crops)]

fig, axes = plt.subplots(2, 4, figsize=(16, 8))
for i, col in enumerate(FEATURE_COLUMNS):
    sns.boxplot(data=subset, x="label", y=col, ax=axes.flat[i])
    axes.flat[i].set_title(f"{col} by Crop")
    axes.flat[i].tick_params(axis="x", rotation=45)
axes.flat[-1].axis("off")
plt.tight_layout()
chart3 = OUTPUT_DIR / "bivariate_boxplots.png"
plt.savefig(chart3, dpi=120, bbox_inches="tight")
plt.close()

print("Bivariate charts saved:")
print(f"  {chart1}")
print(f"  {chart2}")
print(f"  {chart3}")
