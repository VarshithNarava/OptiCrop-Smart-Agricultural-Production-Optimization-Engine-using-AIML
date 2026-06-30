"""Data loading and column normalization for OptiCrop."""

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Crop_recommendation.csv"

COLUMN_MAP = {
    "Nitrogen": "N",
    "Phosphorus": "P",
    "Potassium": "K",
    "Temperature": "temperature",
    "Humidity": "humidity",
    "pH_Value": "ph",
    "Rainfall": "rainfall",
    "Crop": "label",
    "N": "N",
    "P": "P",
    "K": "K",
    "temperature": "temperature",
    "humidity": "humidity",
    "ph": "ph",
    "rainfall": "rainfall",
    "label": "label",
}

FEATURE_COLUMNS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def load_dataset(path: Path | None = None) -> pd.DataFrame:
    """Load and normalize the crop recommendation dataset."""
    df = pd.read_csv(path or DATA_PATH)
    df = df.rename(columns=COLUMN_MAP)
    df["label"] = df["label"].str.strip().str.lower()
    return df
