"""Splitting Data into Train and Test Sets — Epic 3: Data Pre-processing
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np
from sklearn.model_selection import train_test_split
from utils.data_loader import FEATURE_COLUMNS
from utils.preprocessing import clean_dataset, encode_labels, scale_features

print("=" * 60)
print("Splitting Data into Train and Test Sets")
print("=" * 60)

df = clean_dataset()
X = df[FEATURE_COLUMNS]
y = df["label"]

y_encoded, label_encoder = encode_labels(y)
X_scaled, scaler = scale_features(X, fit=True)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled,
    y_encoded,
    test_size=0.2,
    random_state=42,
    stratify=y_encoded,
)

print(f"\nTotal samples:     {len(df)}")
print(f"Features:          {FEATURE_COLUMNS}")
print(f"Classes (crops):   {len(label_encoder.classes_)}")
print(f"\nTrain set:         {X_train.shape[0]} samples ({X_train.shape[0]/len(df)*100:.0f}%)")
print(f"Test set:          {X_test.shape[0]} samples ({X_test.shape[0]/len(df)*100:.0f}%)")
print(f"Feature shape:     {X_train.shape[1]} dimensions")

# Class distribution in train/test
unique, counts = np.unique(y_train, return_counts=True)
print(f"\nTrain class distribution: min={counts.min()}, max={counts.max()}, mean={counts.mean():.1f}")

unique_test, counts_test = np.unique(y_test, return_counts=True)
print(f"Test class distribution:  min={counts_test.min()}, max={counts_test.max()}, mean={counts_test.mean():.1f}")

print("\nSplit complete. Ready for model training (Epic 4).")
