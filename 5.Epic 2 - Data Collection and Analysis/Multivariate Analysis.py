"""Multivariate Analysis — Epic 2: Data Collection and Analysis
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
print("Multivariate Analysis")
print("=" * 60)

df = load_dataset()
sns.set_theme(style="whitegrid")

# Correlation heatmap
corr = df[FEATURE_COLUMNS].corr()
fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, fmt=".2f", ax=ax)
ax.set_title("Feature Correlation Matrix")
chart1 = OUTPUT_DIR / "multivariate_correlation.png"
plt.savefig(chart1, dpi=120, bbox_inches="tight")
plt.close()

print("Correlation matrix:")
print(corr.round(3).to_string())

# Pair plot (sample for performance)
sample = df.sample(min(300, len(df)), random_state=42)
g = sns.pairplot(sample, vars=["N", "P", "K", "temperature"], hue="label", diag_kind="kde", corner=True)
g.fig.suptitle("Multivariate Pair Plot (sampled)", y=1.02)
chart2 = OUTPUT_DIR / "multivariate_pairplot.png"
g.savefig(chart2, dpi=100, bbox_inches="tight")
plt.close("all")

print(f"\nCharts saved:")
print(f"  {chart1}")
print(f"  {chart2}")
