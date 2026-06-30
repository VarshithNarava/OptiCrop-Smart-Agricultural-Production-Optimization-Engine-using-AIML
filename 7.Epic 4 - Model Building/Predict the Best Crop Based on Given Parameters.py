"""Predict the Best Crop Based on Given Parameters — Epic 4: Model Building
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.model_service import recommend_crops, assess_crop_suitability

print("=" * 60)
print("Predict the Best Crop Based on Given Parameters")
print("=" * 60)

# Sample field conditions
sample_inputs = [
    {
        "name": "Monsoon field (high rainfall)",
        "params": {"N": 90, "P": 42, "K": 43, "temperature": 28, "humidity": 85, "ph": 6.5, "rainfall": 250},
    },
    {
        "name": "Moderate temperate field",
        "params": {"N": 50, "P": 35, "K": 30, "temperature": 22, "humidity": 70, "ph": 6.8, "rainfall": 150},
    },
    {
        "name": "Dry warm field",
        "params": {"N": 70, "P": 40, "K": 35, "temperature": 32, "humidity": 55, "ph": 7.0, "rainfall": 80},
    },
]

for sample in sample_inputs:
    print(f"\n--- {sample['name']} ---")
    p = sample["params"]
    print(f"Input: N={p['N']}, P={p['P']}, K={p['K']}, temp={p['temperature']}, "
          f"humidity={p['humidity']}, pH={p['ph']}, rainfall={p['rainfall']}")

    try:
        result = recommend_crops(p, top_n=5)
        print(f"\nRecommended crop: {result['recommended_crop']} ({result['confidence']}% confidence)")
        print("Top 5 alternatives:")
        for i, alt in enumerate(result["top_crops"], 1):
            print(f"  {i}. {alt['crop']:15s} {alt['confidence']}%")

        # Suitability check for the recommended crop
        suitability = assess_crop_suitability(p, result["recommended_crop"])
        if "error" not in suitability:
            print(f"\nSuitability for {result['recommended_crop']}: "
                  f"{suitability['overall_score']:.1f}/100 ({suitability['suitability_level']})")
    except FileNotFoundError:
        print("\nModel not found. Run training first:")
        print("  python train_model.py")
        break

print("\nPredictions powered by utils/model_service.py (used by Flask API).")
