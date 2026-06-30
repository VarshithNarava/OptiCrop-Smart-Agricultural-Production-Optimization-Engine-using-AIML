"""Download the Dataset — Epic 2: Data Collection and Analysis
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DATA_DIR = ROOT / "data"
DATASET_NAME = "Crop_recommendation.csv"
SOURCE = DATA_DIR / DATASET_NAME

print("=" * 60)
print("Download the Dataset")
print("=" * 60)

if SOURCE.exists():
    size_kb = SOURCE.stat().st_size / 1024
    print(f"Dataset already present: {SOURCE}")
    print(f"File size: {size_kb:.1f} KB")
else:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Dataset not found at {SOURCE}")
    print("\nDownload from one of these sources:")
    print("  • Kaggle: Crop Recommendation Dataset")
    print("  • Mendeley: Smart Agriculture Crop Recommendation")
    print(f"\nSave the file as: {DATA_DIR / DATASET_NAME}")

print("\nExpected columns: N, P, K, temperature, humidity, ph, rainfall, label")
print("Expected rows: ~2,200 samples | Crops: 22 types")
