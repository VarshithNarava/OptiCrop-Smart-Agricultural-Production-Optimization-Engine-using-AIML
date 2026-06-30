# Literature Survey


---

## Overview

This literature survey summarizes existing research on crop recommendation systems using machine learning and soil-climate data analysis.

---

## Related Work

### 1. Crop Recommendation Using ML
Several studies demonstrate that supervised learning models (Random Forest, SVM, KNN) achieve high accuracy on crop recommendation datasets with NPK and climate features.

| Study | Method | Accuracy |
|-------|--------|----------|
| Patil & Kale (2016) | Naive Bayes on soil data | ~92% |
| Sujatha & Isakki (2019) | Random Forest on NPK + climate | ~95% |
| Gandhi & Srivastava (2020) | Ensemble methods | ~96% |

### 2. Soil Nutrient Analysis
- **Nitrogen (N)** — Critical for leaf growth and chlorophyll production
- **Phosphorus (P)** — Essential for root development and flowering
- **Potassium (K)** — Improves disease resistance and fruit quality
- **pH** — Determines nutrient availability; most crops prefer pH 5.5–7.5

### 3. Climate Factors in Agriculture
- Temperature and humidity directly affect crop germination and growth cycles
- Rainfall patterns define Kharif (monsoon) vs Rabi (winter) cropping seasons in India
- Climate-smart agriculture emphasizes data-driven crop selection

### 4. Clustering in Agriculture
- **K-Means clustering** groups similar environmental profiles without labels
- Useful for discovering natural crop zones and seasonal patterns
- Silhouette score measures cluster quality

---

## Dataset Reference

This project uses the **Crop Recommendation Dataset** (Kaggle / Mendeley):
- 2,200 samples
- 7 numerical features + 1 crop label
- 22 crop types including rice, maize, cotton, chickpea, etc.

---

## Gap Identified

Most existing solutions are either:
- Command-line scripts without a user-friendly interface, or
- Mobile apps without research/policy analytics

**OptiCrop** addresses this gap by combining:
1. Farmer-facing crop recommendation and suitability tools
2. Researcher-facing analytics dashboard
3. Seasonal crop extraction for Indian agricultural calendar

---

## References

1. Patil, S. G., & Kale, N. R. (2016). *Crop suitability analysis using data mining.*
2. Sujatha, R., & Isakki, P. (2019). *Application of data mining techniques for crop prediction.*
3. Gandhi, N., & Srivastava, S. (2020). *Machine learning for smart agriculture.*
4. Scikit-learn Documentation — Classification and Clustering: https://scikit-learn.org
