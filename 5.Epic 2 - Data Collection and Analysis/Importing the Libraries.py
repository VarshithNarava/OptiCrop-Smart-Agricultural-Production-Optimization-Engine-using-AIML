"""Importing the Libraries — Epic 2: Data Collection and Analysis
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

print("=" * 60)
print("Importing the Libraries")
print("=" * 60)

# Data manipulation
import numpy as np
import pandas as pd

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

# Statistics
from scipy import stats

# Machine learning
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Project utilities
from utils.data_loader import FEATURE_COLUMNS, load_dataset

print("Libraries imported successfully:\n")
print(f"  NumPy       {np.__version__}")
print(f"  Pandas      {pd.__version__}")
print(f"  Matplotlib  {plt.matplotlib.__version__}")
print(f"  Seaborn     {sns.__version__}")
print(f"\nFeature columns: {FEATURE_COLUMNS}")

df = load_dataset()
print(f"Dataset loaded: {df.shape[0]} rows × {df.shape[1]} columns")
