# Build Python Backend Code

---

## Overview

The Flask backend serves HTML pages and JSON API endpoints, connecting the trained ML models to the web frontend.

## Main Application

**File:** `app.py`

```python
from flask import Flask, jsonify, render_template, request
from utils.model_service import recommend_crops, assess_crop_suitability
from utils.preprocessing import validate_input
```

## Backend Module Structure

```
utils/
├── data_loader.py       # Load Crop_recommendation.csv
├── preprocessing.py     # Clean, scale, validate input
├── model_trainer.py       # Train & compare ML models
├── model_service.py       # Inference: recommend & assess
├── seasonal_crops.py      # Seasonal extraction logic
└── analytics.py           # Research hub charts & insights
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/recommend` | POST | Get top crop recommendations |
| `/api/suitability` | POST | Assess crop suitability score |
| `/api/crops` | GET | List all available crops |
| `/api/seasonal` | GET | Crops by season (`?season=kharif`) |
| `/api/seasonal/recommend` | POST | Season-aware recommendations |
| `/api/seasonal/clusters` | GET | K-Means cluster analysis |
| `/api/research/summary` | GET | Dataset summary for researchers |

## Example API Request

```json
POST /api/recommend
{
  "N": 90,
  "P": 42,
  "K": 43,
  "temperature": 21,
  "humidity": 82,
  "ph": 6.5,
  "rainfall": 203
}
```

## Example API Response

```json
{
  "recommended_crop": "rice",
  "confidence": 94.5,
  "top_crops": [
    {"crop": "rice", "confidence": 94.5},
    {"crop": "jute", "confidence": 2.1}
  ]
}
```

## Model Artifacts Used

| File | Purpose |
|------|---------|
| `models/crop_model.pkl` | Best trained classifier |
| `models/scaler.pkl` | StandardScaler for features |
| `models/label_encoder.pkl` | Crop label encoding |
| `models/crop_profiles.pkl` | Per-crop optimal ranges |
| `models/kmeans_model.pkl` | K-Means clustering model |

## Training Entry Point

**File:** `train_model.py` — Runs full pipeline and saves artifacts before starting the app.
