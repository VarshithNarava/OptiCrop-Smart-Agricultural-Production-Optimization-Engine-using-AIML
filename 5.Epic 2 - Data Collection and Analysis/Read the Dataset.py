"""Read the Dataset — Epic 2: Data Collection and Analysis
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd
from utils.data_loader import FEATURE_COLUMNS, load_dataset

print("=" * 60)
print("Read the Dataset")
print("=" * 60)

df = load_dataset()

print(f"\nShape: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"\nColumns: {list(df.columns)}")
print(f"\nData types:\n{df.dtypes}")
print(f"\nFirst 5 rows:\n{df.head()}")
print(f"\nBasic statistics:\n{df[FEATURE_COLUMNS].describe()}")
print(f"\nUnique crops ({df['label'].nunique()}): {sorted(df['label'].unique())}")
print(f"\nCrop distribution (top 5):\n{df['label'].value_counts().head()}")
