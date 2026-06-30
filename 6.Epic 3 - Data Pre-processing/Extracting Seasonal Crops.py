"""Extracting Seasonal Crops — Epic 3: Data Pre-processing
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.seasonal_crops import (
    CROP_SEASONS,
    SEASON_INFO,
    extract_crops_by_season,
    extract_seasonal_profiles_from_data,
)

print("=" * 60)
print("Extracting Seasonal Crops")
print("=" * 60)

for season, info in SEASON_INFO.items():
    print(f"\n{info['name']} ({season.upper()})")
    print(f"  Period: {info['period']}")
    print(f"  Description: {info['description']}")

print("\n" + "-" * 60)
print("Crops by Season:")
print("-" * 60)

for season in ["kharif", "rabi", "zaid", "perennial"]:
    crops = extract_crops_by_season(season)
    print(f"\n  {season.upper()} ({len(crops)} crops):")
    print(f"    {', '.join(crops)}")

profiles = extract_seasonal_profiles_from_data()
print("\n" + "-" * 60)
print("Seasonal Environmental Profiles (from dataset):")
print("-" * 60)
for season, profile in profiles.items():
    print(f"\n  {season.upper()}:")
    for param, stats in profile.items():
        print(f"    {param:12s} mean={stats['mean']:.1f}  range=[{stats['min']:.1f}, {stats['max']:.1f}]")
