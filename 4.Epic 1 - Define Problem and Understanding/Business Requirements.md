# Business Requirements


---

## Functional Requirements

### FR-1: Crop Recommendation (Scenario 1)
- System shall accept N, P, K, temperature, humidity, pH, and rainfall as input
- System shall return the best-matching crop with a confidence percentage
- System shall provide top 5 alternative crop recommendations

### FR-2: Crop Suitability Assessment (Scenario 2)
- User shall select a specific crop from the 22 available crops
- System shall evaluate each parameter against the crop's optimal profile
- System shall return an overall suitability score and per-parameter breakdown

### FR-3: Research & Policy Hub (Scenario 3)
- System shall display dataset summary statistics
- System shall generate correlation and distribution charts
- System shall provide NPK demand insights and sustainability recommendations

### FR-4: Seasonal Crop Extraction
- System shall classify crops by Kharif, Rabi, Zaid, and Perennial seasons
- System shall infer growing season from environmental conditions
- System shall filter recommendations by season

### FR-5: Model Training Pipeline
- System shall preprocess data (null handling, outlier removal, scaling)
- System shall compare multiple ML algorithms
- System shall persist the best model as `.pkl` files

## Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | Web UI shall be responsive on desktop and mobile |
| NFR-2 | API responses shall complete within 2 seconds |
| NFR-3 | Input validation shall reject out-of-range values |
| NFR-4 | Code shall be modular (utils/, templates/, static/) |
| NFR-5 | Application shall run on Python 3.10+ with Flask |

## Technical Requirements

| Component | Technology |
|-----------|------------|
| Backend | Flask (Python) |
| ML Framework | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Frontend | HTML, CSS, JavaScript |
| Model Storage | Joblib (Pickle) |
| Dataset | Crop_recommendation.csv (2,200 rows, 22 crops) |

## Constraints

- Offline-capable after initial model training
- No external database required (CSV + pickle files)
- Educational/academic project scope
