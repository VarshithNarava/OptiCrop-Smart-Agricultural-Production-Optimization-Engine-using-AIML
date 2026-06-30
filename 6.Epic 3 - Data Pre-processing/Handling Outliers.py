"""Handling Outliers — Epic 3: Data Pre-processing
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import matplotlib.pyplot as plt
import seaborn as sns
from utils.data_loader import FEATURE_COLUMNS, load_dataset
from utils.preprocessing import clean_dataset

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("Handling Outliers")
print("=" * 60)

df_raw = load_dataset()
df_clean = clean_dataset(df_raw)

print(f"\nOutlier handling: 1st–99th percentile trimming per feature")
print(f"  Rows before: {len(df_raw)}")
print(f"  Rows after:  {len(df_clean)}")
print(f"  Rows removed: {len(df_raw) - len(df_clean)}")

print("\nPer-feature range comparison (raw vs cleaned):")
for col in FEATURE_COLUMNS:
    print(f"  {col:12s} raw=[{df_raw[col].min():6.1f}, {df_raw[col].max():6.1f}]  "
          f"clean=[{df_clean[col].min():6.1f}, {df_clean[col].max():6.1f}]")

# Box plots before and after
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
df_melt_raw = df_raw[FEATURE_COLUMNS].melt(var_name="Feature", value_name="Value")
df_melt_clean = df_clean[FEATURE_COLUMNS].melt(var_name="Feature", value_name="Value")

sns.boxplot(data=df_melt_raw, x="Feature", y="Value", ax=axes[0])
axes[0].set_title("Before Outlier Removal")
axes[0].tick_params(axis="x", rotation=45)

sns.boxplot(data=df_melt_clean, x="Feature", y="Value", ax=axes[1])
axes[1].set_title("After Outlier Removal (1–99 percentile)")
axes[1].tick_params(axis="x", rotation=45)

plt.tight_layout()
chart_path = OUTPUT_DIR / "outlier_handling.png"
plt.savefig(chart_path, dpi=120, bbox_inches="tight")
plt.close()
print(f"\nChart saved: {chart_path}")
